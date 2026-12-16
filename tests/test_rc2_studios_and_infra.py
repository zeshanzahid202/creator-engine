"""Comprehensive RC.2 Tests: Image Studio, Animation WebM, Clipping Batch, Analytics, AI Video, Publishing & Providers."""

import io
import json
import os
import secrets
import shutil
import subprocess
import uuid
import zipfile

import cv2
import httpx
import numpy as np
from fastapi.testclient import TestClient

from app.core.database import AsyncSessionLocal, init_db
from app.main import app
from engines.enhancement.image_studio import inspect_image_metadata, process_image_pipeline
from engines.intelligence.provider_registry import (
    classify_provider_error,
    configure_provider_runtime,
    test_provider_connection as probe_provider_connection,
)
from engines.rendering.animation_exporter import ANIMATION_PRESETS, build_animations_for_scene, export_animated_scene
from engines.rendering.utils.ffmpeg_base import evaluate_commercial_media_compliance


def _make_sample_png(path: str, w: int = 320, h: int = 240) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[:, :] = (40, 28, 20)
    cv2.rectangle(img, (40, 40), (w - 40, h - 40), (223, 213, 73), -1)
    cv2.putText(img, "RC2", (w // 2 - 40, h // 2 + 10), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (16, 17, 22), 3)
    assert cv2.imwrite(path, img)


def _make_sample_webm(path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg, "ffmpeg required"
    cmd = [
        ffmpeg, "-y",
        "-f", "lavfi", "-i", "testsrc=duration=1.6:size=320x240:rate=24",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=1.6",
        "-c:v", "libvpx-vp9", "-b:v", "300k", "-pix_fmt", "yuv420p",
        "-c:a", "libopus", "-b:a", "64k",
        path,
    ]
    subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)


def test_cb01_02_03_media_license_audit_detects_pyav_gpl_and_webm():
    audit = evaluate_commercial_media_compliance()
    assert audit["royalty_free_webm_ready"] is True
    assert "libvpx-vp9" in audit["supported_royalty_free_video"]
    assert "libopus" in audit["supported_royalty_free_audio"]
    pkg_map = {item["package"]: item for item in audit["python_wheel_media_dlls"]}
    if "av" in pkg_map:
        assert "libx264-165-0f71f37cf3f3ee0e2ecac2b06829e9ff.dll" in pkg_map["av"]["gpl_codec_dlls_detected"]


def test_image_studio_pipeline_all_transforms(tmp_path):
    src = str(tmp_path / "src.png")
    _make_sample_png(src)
    meta = inspect_image_metadata(src)
    assert meta["width"] == 320 and meta["height"] == 240

    out_webp = str(tmp_path / "out.webp")
    res_webp = process_image_pipeline(
        src,
        out_webp,
        {
            "crop": {"x": 10, "y": 10, "width": 280, "height": 200},
            "rotate_deg": 90,
            "flip": "horizontal",
            "brightness": 8,
            "contrast": 1.15,
            "saturation": 1.2,
            "filter_preset": "brand_tint",
            "brand_hex": "#49D5DF",
            "aspect_ratio": "9:16",
            "quality": 85,
            "format": "webp",
        },
    )
    assert res_webp["format"] == "webp"
    assert res_webp["width"] == 1080 and res_webp["height"] == 1920
    assert res_webp["file_size_bytes"] > 0

    out_bg = str(tmp_path / "matte.png")
    res_bg = process_image_pipeline(src, out_bg, {"upscale_2x": True, "remove_background": True, "format": "png"})
    assert res_bg["width"] == 640 and res_bg["height"] == 480
    assert res_bg["channels"] == 4
    assert res_bg["background_removal_mode"] == "opencv_grabcut_heuristic"


def test_rc2_full_api_image_animation_clipping_analytics_publishing_and_ai(tmp_path):
    import asyncio
    from engines.reflow.reflow_solver import get_scene_templates

    asyncio.run(init_db())
    email = f"rc2_{uuid.uuid4().hex[:8]}@example.test"
    pw = "StrongRC2Pass!2026"

    with TestClient(app) as client:
        # Health & media compliance
        r_hl = client.get("/api/v1/health")
        assert r_hl.status_code == 200
        assert "MediaPipe" not in json.dumps(r_hl.json())
        assert client.get("/api/v1/health/media-license").status_code == 200

        # Auth & workspace
        r_reg = client.post("/api/v1/auth/register", json={"email": email, "password": pw, "full_name": "RC2 Tester"})
        assert r_reg.status_code == 200
        tok = r_reg.json()["data"]["access_token"]
        hdr = {"Authorization": f"Bearer {tok}"}

        ws_id = client.get("/api/v1/workspaces/", headers=hdr).json()["data"][0]["id"]
        proj_id = client.post("/api/v1/projects/", headers=hdr, json={"workspace_id": ws_id, "title": "RC2 Launch"}).json()["data"]["id"]

        # 1. AI Provider Registry: config masking, probe, brief, voice, SSE stream, fail-closed unconfigured
        r_cfg = client.put(
            "/api/v1/writing/providers/config",
            headers=hdr,
            json={"workspace_id": ws_id, "gemini_model": "gemini-2.5-flash", "gemini_api_key": "dummy-invalid-key-short"},
        )
        assert r_cfg.status_code == 200
        assert "dummy-invalid" not in json.dumps(r_cfg.json())

        r_probe = client.post("/api/v1/writing/providers/test", headers=hdr, json={"workspace_id": ws_id, "provider": "deterministic"})
        assert r_probe.status_code == 200 and r_probe.json()["data"]["reachable"] is True

        r_gem_fail = client.post(
            "/api/v1/writing/generate",
            headers=hdr,
            json={"workspace_id": ws_id, "project_id": proj_id, "topic": "Test AI", "mode": "gemini", "allow_deterministic_fallback": False},
        )
        assert r_gem_fail.status_code == 503

        r_brief = client.post(
            "/api/v1/writing/brief",
            headers=hdr,
            json={"workspace_id": ws_id, "product_name": "Helios Drone", "target_audience": "Logistics Ops", "goal": "Book demos", "mode": "deterministic"},
        )
        assert r_brief.status_code == 200 and r_brief.json()["data"]["ai_generated"] is False

        r_voice = client.post(
            "/api/v1/writing/brand-voice",
            headers=hdr,
            json={"workspace_id": ws_id, "brand_name": "Helios", "industry": "Robotics", "target_audience": "Logistics", "mode": "deterministic"},
        )
        assert r_voice.status_code == 200 and len(r_voice.json()["data"]["voice_principles"]) == 3

        r_stream = client.post(
            "/api/v1/writing/stream",
            headers=hdr,
            json={"workspace_id": ws_id, "project_id": proj_id, "topic": "Autonomous Fleet", "mode": "deterministic"},
        )
        assert r_stream.status_code == 200 and "event" in r_stream.text

        # Reset runtime session override cleanly
        configure_provider_runtime({"gemini_api_key": None})

        # 2. Image Studio API + Scene integration
        img_file = str(tmp_path / "hero.png")
        _make_sample_png(img_file)
        with open(img_file, "rb") as fh:
            r_up = client.post(
                "/api/v1/images/upload",
                headers=hdr,
                data={"workspace_id": ws_id, "project_id": proj_id, "rights_confirmed": "true"},
                files={"file": ("hero.png", fh, "image/png")},
            )
        assert r_up.status_code == 201
        img_id = r_up.json()["data"]["id"]

        r_proc = client.post(
            f"/api/v1/images/{img_id}/process",
            headers=hdr,
            json={"brightness": 10, "contrast": 1.1, "aspect_ratio": "1:1", "format": "webp", "save_to_assets": True},
        )
        assert r_proc.status_code == 201
        assert r_proc.json()["data"]["format"] == "webp"
        dl_webp = client.get(r_proc.json()["data"]["download_url"], headers=hdr)
        assert dl_webp.status_code == 200 and dl_webp.content[:4] == b"RIFF"

        # 3. Animation Studio MVP
        tpl = get_scene_templates()[0]["scene"]
        scn_id = client.post(
            "/api/v1/scenes/",
            headers=hdr,
            json={"workspace_id": ws_id, "project_id": proj_id, "title": "Motion Promo", "scene": tpl},
        ).json()["data"]["id"]

        assert client.post(f"/api/v1/images/{r_proc.json()['data']['saved_asset_id']}/insert-to-scene/{scn_id}", headers=hdr).status_code == 200
        assert client.get("/api/v1/scenes/animations/presets", headers=hdr).status_code == 200
        r_anim_pre = client.post(
            f"/api/v1/scenes/{scn_id}/animate-preset",
            headers=hdr,
            json={"preset_id": "kinetic_headline", "duration_ms": 1200},
        )
        assert r_anim_pre.status_code == 200 and len(r_anim_pre.json()["data"]["scene"]["animations"]) >= 1

        r_anim_exp = client.post(
            f"/api/v1/scenes/{scn_id}/animate-export",
            headers=hdr,
            json={"duration_ms": 800, "fps": 10, "format": "webm"},
        )
        assert r_anim_exp.status_code == 201
        assert r_anim_exp.json()["data"]["file_size_bytes"] > 500
        dl_anim = client.get(r_anim_exp.json()["data"]["download_url"], headers=hdr)
        assert dl_anim.status_code == 200 and dl_anim.content[:4] == b"\x1a\x45\xdf\xa3"

        # 4. Smart Clipping Studio + Honest Speech Check + Multi-Clip Batch ZIP
        vid_file = str(tmp_path / "sample.webm")
        _make_sample_webm(vid_file)
        with open(vid_file, "rb") as fh:
            r_vup = client.post(
                "/api/v1/media/upload",
                headers=hdr,
                data={"workspace_id": ws_id, "project_id": proj_id, "rights_confirmed": "true"},
                files={"file": ("sample.webm", fh, "video/webm")},
            )
        assert r_vup.status_code == 201
        vid_id = r_vup.json()["data"]["id"]

        r_insp = client.post("/api/v1/clipping/inspect-scenes", headers=hdr, json={"media_asset_id": vid_id, "run_transcription": True})
        assert r_insp.status_code == 200
        assert len(r_insp.json()["scenes"]) >= 1
        assert r_insp.json()["transcript_status"] in ("unavailable_offline", "ready")

        r_bclip = client.post(
            "/api/v1/clipping/batch-export",
            headers=hdr,
            json={
                "media_asset_id": vid_id,
                "captions_srt": "1\n00:00:00,000 --> 00:00:01,000\nHelios RC2\n",
                "clips": [
                    {"title": "Hook Vertical", "start_sec": 0.0, "end_sec": 1.0, "aspect_ratio": "9:16", "overlay_text": "Helios 2026"}
                ],
            },
        )
        assert r_bclip.status_code == 201
        dl_zip = client.get(r_bclip.json()["download_url"], headers=hdr)
        assert dl_zip.status_code == 200
        with zipfile.ZipFile(io.BytesIO(dl_zip.content), "r") as zf:
            names = zf.namelist()
            assert "captions.srt" in names and any(n.endswith(".webm") for n in names)

        # 5. AI Video Gen Fail-Closed Check
        assert client.get("/api/v1/video-gen/providers/status", headers=hdr).status_code == 200
        r_vg = client.post(
            "/api/v1/video-gen/jobs",
            headers=hdr,
            json={"workspace_id": ws_id, "provider": "comfyui_local", "mode": "text_to_video", "prompt": "Test fails closed when offline"},
        )
        assert r_vg.status_code == 503

        # 6. Social Publishing Calendar & Fail-Closed OAuth Check
        assert client.get(f"/api/v1/publishing/providers?workspace_id={ws_id}", headers=hdr).status_code == 200
        r_post = client.post(
            "/api/v1/publishing/posts",
            headers=hdr,
            json={"workspace_id": ws_id, "project_id": proj_id, "platform": "linkedin", "title": "Helios Debut", "caption": "Autonomous safety check", "aspect_ratio": "16:9"},
        )
        assert r_post.status_code == 201
        post_id = r_post.json()["data"]["id"]
        assert client.post(f"/api/v1/publishing/posts/{post_id}/publish", headers=hdr).status_code == 503
        assert client.get(f"/api/v1/publishing/calendar.ics?workspace_id={ws_id}", headers=hdr).status_code == 200

        # 7. Creator Analytics Real DB Telemetry & CSV Export
        r_an = client.get(f"/api/v1/usage/analytics?workspace_id={ws_id}&days=30", headers=hdr)
        assert r_an.status_code == 200
        an = r_an.json()["data"]
        assert an["summary"]["projects_created"] >= 1
        assert an["summary"]["designs_created"] >= 1
        assert an["summary"]["successful_renders"] >= 2
        assert "webp" in an["export_formats"] and "webm" in an["export_formats"]
        r_csv = client.get(f"/api/v1/usage/analytics/export?workspace_id={ws_id}&days=30", headers=hdr)
        assert r_csv.status_code == 200 and "successful_renders" in r_csv.text


def test_error_classification_and_offline_probe():
    import asyncio
    res = asyncio.run(probe_provider_connection("byok"))
    assert res["error_class"] == "UNCONFIGURED"
    assert classify_provider_error(httpx.ConnectError("refused")) == "CONNECTION_ERROR"
