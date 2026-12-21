"""
Step 18 Verification — Standalone Animation & Motion Design
Tests creating an animation project without Design Studio, animating >=3 properties
(opacity, y_offset, rotation) with easing, saving & reopening, exporting playable
WebM matching duration/FPS, and comparing decoded frames at keyframe timestamps.
"""

import asyncio
import json
import subprocess
import uuid

import cv2
import httpx
import numpy as np
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.rendering.utils.ffmpeg_base import get_ffprobe_binary


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step18_anim.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step18-animation-studio-test-secret-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine, "tmp_path": tmp_path}


def test_step18_standalone_animation_keyframes_and_webm_export(isolated_env):
    asyncio.run(_run_step18(isolated_env))


async def _run_step18(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    ffprobe_bin = get_ffprobe_binary()
    tmp = isolated_env["tmp_path"]

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver", timeout=120.0) as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step18_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Motion Designer"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        # 1. Create standalone motion project
        create_res = await client.post(
            "/api/v1/scenes/",
            headers=headers,
            json={"workspace_id": ws_id, "title": "Step 18 Motion Project", "template_id": "tpl_product_launch"},
        )
        assert create_res.status_code == 201, create_res.text
        scn_id = create_res.json()["data"]["id"]
        scene = create_res.json()["data"]["scene"]
        target_layer_id = scene["layers"][0]["id"]

        # 2. Animate >=3 properties with easing & save
        scene["animations"] = [
            {
                "layerId": target_layer_id,
                "property": "opacity",
                "keyframes": [
                    {"timeMs": 0, "value": 0.0, "easing": "easeInOut"},
                    {"timeMs": 1500, "value": 1.0, "easing": "easeInOut"},
                ],
            },
            {
                "layerId": target_layer_id,
                "property": "y_offset",
                "keyframes": [
                    {"timeMs": 0, "value": -120.0, "easing": "easeOut"},
                    {"timeMs": 1500, "value": 80.0, "easing": "easeOut"},
                ],
            },
            {
                "layerId": target_layer_id,
                "property": "rotation",
                "keyframes": [
                    {"timeMs": 0, "value": 0.0, "easing": "linear"},
                    {"timeMs": 1500, "value": 45.0, "easing": "linear"},
                ],
            },
        ]
        upd = await client.put(
            f"/api/v1/scenes/{scn_id}",
            headers=headers,
            json={"scene": scene, "change_summary": "Animated 3 properties with easing"},
        )
        assert upd.status_code == 200, upd.text

        # 3. Reopen & verify persisted animations
        reopened = await client.get(f"/api/v1/scenes/{scn_id}", headers=headers)
        assert reopened.status_code == 200
        assert len(reopened.json()["data"]["scene"]["animations"]) == 3

        # 4. Export playable WebM & verify duration, FPS, and frame delta between keyframes
        exp = await client.post(
            f"/api/v1/scenes/{scn_id}/animate-export",
            headers=headers,
            json={"duration_ms": 1500, "fps": 15},
        )
        assert exp.status_code == 201, exp.text
        edata = exp.json()["data"]
        assert edata["fps"] == 15
        assert edata["frame_count"] >= 20

        dl = await client.get(edata["download_url"], headers=headers)
        assert dl.status_code == 200
        out_webm = str(tmp / "step18_motion.webm")
        with open(out_webm, "wb") as f:
            f.write(dl.content)

        probe = subprocess.run(
            [ffprobe_bin, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", out_webm],
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert probe.returncode == 0
        pjson = json.loads(probe.stdout)
        assert float(pjson["format"]["duration"]) == pytest.approx(1.5, abs=0.35)

        cap = cv2.VideoCapture(out_webm)
        frames = []
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            frames.append(fr)
        cap.release()
        assert len(frames) >= 15
        delta = np.abs(frames[-1].astype(np.float32) - frames[0].astype(np.float32))
        assert float(np.mean(delta)) > 0.05 and float(np.max(delta)) > 20.0
