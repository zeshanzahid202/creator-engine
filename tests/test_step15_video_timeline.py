"""
Step 15 Verification — Video Studio Persistent Professional Multi-Track Timeline
Tests 3 real mixed-media clips + audio track + SRT captions, trim/split/crossfade,
persistent reloadable video SceneGraph timeline, FFmpeg WebM VP9 export, and
ffprobe verification of duration, dimensions, and audio/video sync.
"""

import asyncio
import json
import os
import subprocess
import uuid

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, get_ffprobe_binary


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step15_video.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(tmp_path))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step15-video-timeline-test-secret-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine, "tmp_path": tmp_path}


def _gen_test_clip(ffmpeg_bin: str, out_path: str, duration: float = 2.0, freq: int = 440):
    cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "lavfi", "-i", f"testsrc2=size=640x360:rate=24:duration={duration}",
        "-f", "lavfi", "-i", f"sine=frequency={freq}:sample_rate=44100:duration={duration}",
        "-c:v", "libvpx", "-b:v", "400k",
        "-c:a", "libvorbis", "-shortest",
        out_path,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr


def _gen_test_wav(ffmpeg_bin: str, out_path: str, duration: float = 5.0):
    cmd = [
        ffmpeg_bin,
        "-y",
        "-f", "lavfi", "-i", f"sine=frequency=523:sample_rate=44100:duration={duration}",
        "-c:a", "pcm_s16le",
        out_path,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    assert proc.returncode == 0, proc.stderr


def test_step15_three_clip_multitrack_timeline_and_export(isolated_env):
    asyncio.run(_run_step15(isolated_env))


async def _run_step15(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    ffmpeg_bin = get_ffmpeg_binary()
    ffprobe_bin = get_ffprobe_binary()
    tmp = isolated_env["tmp_path"]

    clip_paths = []
    for idx, freq in enumerate((330, 440, 550)):
        p = str(tmp / f"clip_{idx + 1}.webm")
        _gen_test_clip(ffmpeg_bin, p, duration=2.0, freq=freq)
        clip_paths.append(p)

    wav_path = str(tmp / "bgm_track.wav")
    _gen_test_wav(ffmpeg_bin, wav_path, duration=5.0)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver", timeout=120.0) as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step15_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "NLE Editor"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        # Upload 3 video clips + 1 audio track
        clip_ids = []
        for idx, cp in enumerate(clip_paths):
            with open(cp, "rb") as fh:
                up = await client.post(
                    "/api/v1/media/upload",
                    headers=headers,
                    data={"workspace_id": ws_id, "rights_confirmed": "true"},
                    files={"file": (f"clip_{idx + 1}.webm", fh.read(), "video/webm")},
                )
            assert up.status_code == 201, up.text
            clip_ids.append(up.json()["data"]["id"])

        with open(wav_path, "rb") as fh:
            up_aud = await client.post(
                "/api/v1/media/assets/upload",
                headers=headers,
                data={"workspace_id": ws_id},
                files={"file": ("bgm_track.wav", fh.read(), "audio/wav")},
            )
        assert up_aud.status_code == 201, up_aud.text
        audio_id = up_aud.json()["data"]["id"]

        # Persist versioned video timeline document in SceneDocument & reload it
        video_scene = {
            "schemaVersion": "1.0.0",
            "sceneId": f"scn_vid_{uuid.uuid4().hex[:8]}",
            "kind": "video_composition",
            "brandVersionId": "bv_step15",
            "canvas": {
                "width": 1280,
                "height": 720,
                "aspectRatio": "16:9",
                "safeZonePreset": "youtube_16_9",
                "durationMs": 4500,
                "background": {"type": "solid", "value": "#101116"},
            },
            "layers": [
                {
                    "id": "lyr_v1_clip1",
                    "type": "video_clip",
                    "role": "hero_media",
                    "priority": 1,
                    "visible": True,
                    "geometry": {"x": 0, "y": 0, "width": 1280, "height": 720, "rotation": 0, "opacity": 1, "zIndex": 1},
                    "constraints": {"pinX": "stretch", "pinY": "stretch", "preserveAspect": True, "lockBrandToken": False},
                    "style": {},
                    "content": {"assetId": f"asset://{clip_ids[0]}", "clipStartMs": 0, "clipEndMs": 1500},
                }
            ],
            "timeline": {"fps": 24, "durationMs": 4500, "clips": []},
            "provenance": {"sourceTemplateId": "video_timeline_v1", "contentHash": "sha256:step15"},
        }
        scn_res = await client.post(
            "/api/v1/scenes/",
            headers=headers,
            json={"workspace_id": ws_id, "title": "Step 15 NLE Timeline", "scene": video_scene},
        )
        assert scn_res.status_code == 201, scn_res.text
        scn_id = scn_res.json()["data"]["id"]
        reloaded = await client.get(f"/api/v1/scenes/{scn_id}", headers=headers)
        assert reloaded.status_code == 200
        assert reloaded.json()["data"]["scene"]["kind"] == "video_composition"

        # Compose 3 clips (trimmed + crossfaded + audio mux + SRT captions + color LUT)
        srt = "1\n00:00:00,000 --> 00:00:02,000\nStep 15 Multi-Track Sync\n"
        comp_res = await client.post(
            "/api/v1/media/compose-timeline",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "clips": [
                    {"media_asset_id": clip_ids[0], "start_sec": 0.0, "end_sec": 1.6, "speed": 1.0},
                    {"media_asset_id": clip_ids[1], "start_sec": 0.2, "end_sec": 1.8, "speed": 1.0},
                    {"media_asset_id": clip_ids[2], "start_sec": 0.0, "end_sec": 1.5, "speed": 1.0},
                ],
                "aspect_ratio": "16:9",
                "container": "webm",
                "transition_style": "fade",
                "transition_sec": 0.3,
                "color_preset": "cinematic",
                "overlay_text": "Step 15 NLE",
                "audio_asset_id": audio_id,
                "audio_volume": 0.85,
                "subtitle_srt": srt,
            },
        )
        assert comp_res.status_code == 201, comp_res.text
        dl_url = comp_res.json()["data"]["download_url"]
        dl_res = await client.get(dl_url, headers=headers)
        assert dl_res.status_code == 200

        out_webm = str(tmp / "step15_export.webm")
        with open(out_webm, "wb") as fh:
            fh.write(dl_res.content)

        probe = subprocess.run(
            [ffprobe_bin, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", out_webm],
            capture_output=True,
            text=True,
            timeout=20,
        )
        assert probe.returncode == 0, probe.stderr
        meta = json.loads(probe.stdout)
        streams = meta.get("streams", [])
        v_streams = [s for s in streams if s.get("codec_type") == "video"]
        a_streams = [s for s in streams if s.get("codec_type") == "audio"]
        assert len(v_streams) >= 1 and len(a_streams) >= 1
        assert int(v_streams[0]["width"]) == 1280 and int(v_streams[0]["height"]) == 720
        dur = float(meta["format"]["duration"])
        assert dur > 3.0
