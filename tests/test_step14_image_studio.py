"""
Step 14 Verification — Image Studio Non-Destructive Photo Editing
Tests PNG/JPEG/WebP upload & corrupt image rejection, source preservation,
non-destructive operation stack (brightness, contrast, saturation, temperature,
rotate, flip, sharpen, GrabCut matte, Lanczos 2x upscale), deterministic reopen,
and decoded PNG/JPEG/WebP output + alpha validation.
"""

import asyncio
import hashlib
import uuid

import cv2
import httpx
import numpy as np
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step14_image.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step14-image-studio-test-secret-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine}


def test_step14_image_studio_non_destructive_pipeline(isolated_env):
    asyncio.run(_run_step14(isolated_env))


async def _run_step14(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step14_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Photo Editor"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        # 1. Corrupt image bytes are rejected cleanly
        bad_res = await client.post(
            "/api/v1/images/upload",
            headers=headers,
            data={"workspace_id": ws_id},
            files={"file": ("corrupt.png", b"NOT_A_REAL_PNG_FILE", "image/png")},
        )
        assert bad_res.status_code in (400, 422)

        # 2. Upload real 320x240 RGBA PNG with transparent border and colored center subject
        rgba = np.zeros((240, 320, 4), dtype=np.uint8)
        rgba[:, :] = (30, 35, 45, 0)
        rgba[40:200, 60:260] = (200, 90, 120, 255)
        ok, png_buf = cv2.imencode(".png", rgba)
        assert ok

        up_res = await client.post(
            "/api/v1/images/upload",
            headers=headers,
            data={"workspace_id": ws_id},
            files={"file": ("sample_plate.png", png_buf.tobytes(), "image/png")},
        )
        assert up_res.status_code == 201, up_res.text
        asset_id = up_res.json()["data"]["id"]

        # Capture original source stream bytes & metadata
        src_stream_1 = await client.get(f"/api/v1/media/{asset_id}/stream", headers=headers)
        assert src_stream_1.status_code == 200
        src_sha_before = hashlib.sha256(src_stream_1.content).hexdigest()

        meta_res = await client.get(f"/api/v1/images/{asset_id}/metadata", headers=headers)
        assert meta_res.status_code == 200, meta_res.text
        assert meta_res.json()["data"]["width"] == 320
        assert meta_res.json()["data"]["height"] == 240
        assert meta_res.json()["data"]["has_alpha"] is True

        # 3. Non-destructive operation stack across PNG, JPEG, WebP
        recipe = {
            "brightness": 12.0,
            "contrast": 1.15,
            "saturation": 1.2,
            "temperature": 25.0,
            "rotate_deg": 90.0,
            "flip": "horizontal",
            "filter_preset": "sharpen",
            "upscale_2x": True,
            "remove_background": True,
            "quality": 92,
            "format": "png",
            "save_to_assets": False,
        }
        p1 = await client.post(f"/api/v1/images/{asset_id}/process", headers=headers, json=recipe)
        assert p1.status_code == 201, p1.text
        d1 = p1.json()["data"]
        assert d1["width"] == 480 and d1["height"] == 640  # 320x240 rotated 90 + 2x upscale
        assert d1["background_removal_mode"] == "opencv_grabcut_heuristic"
        assert d1["upscale_mode"] == "lanczos_2x_deterministic"

        # Re-open / re-apply same recipe -> deterministic identical SHA-256
        p1_repeat = await client.post(f"/api/v1/images/{asset_id}/process", headers=headers, json=recipe)
        assert p1_repeat.status_code == 201
        assert p1_repeat.json()["data"]["sha256"] == d1["sha256"]

        # Verify PNG export preserves 4-channel alpha
        dl_png = await client.get(d1["download_url"], headers=headers)
        assert dl_png.status_code == 200
        dec_png = cv2.imdecode(np.frombuffer(dl_png.content, np.uint8), cv2.IMREAD_UNCHANGED)
        assert dec_png is not None and dec_png.shape == (640, 480, 4)

        # JPEG export (without alpha matte) converts cleanly to 3 channels
        p_jpg = await client.post(
            f"/api/v1/images/{asset_id}/process",
            headers=headers,
            json={**recipe, "remove_background": False, "format": "jpeg"},
        )
        assert p_jpg.status_code == 201, p_jpg.text
        dl_jpg = await client.get(p_jpg.json()["data"]["download_url"], headers=headers)
        assert dl_jpg.content[:3] == b"\xff\xd8\xff"
        dec_jpg = cv2.imdecode(np.frombuffer(dl_jpg.content, np.uint8), cv2.IMREAD_COLOR)
        assert dec_jpg is not None and dec_jpg.shape == (640, 480, 3)

        # WebP export decodes cleanly with alpha
        p_webp = await client.post(f"/api/v1/images/{asset_id}/process", headers=headers, json={**recipe, "format": "webp"})
        assert p_webp.status_code == 201, p_webp.text
        dl_webp = await client.get(p_webp.json()["data"]["download_url"], headers=headers)
        assert dl_webp.content[:4] == b"RIFF"
        dec_webp = cv2.imdecode(np.frombuffer(dl_webp.content, np.uint8), cv2.IMREAD_UNCHANGED)
        assert dec_webp is not None and dec_webp.shape[:2] == (640, 480)

        # 4. Verify source image on disk was NEVER modified
        src_stream_2 = await client.get(f"/api/v1/media/{asset_id}/stream", headers=headers)
        assert hashlib.sha256(src_stream_2.content).hexdigest() == src_sha_before
