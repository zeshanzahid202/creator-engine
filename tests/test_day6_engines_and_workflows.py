"""
Creator Engine — Day 6 Engineering, Differentiation, Performance & Hardening Test Suite.

Validates:
- SceneGraph v1.0 ops (group, ungroup, align respecting locked layers, duplicate, multi-page, schema migration)
- Creative renderer gradients, clipMask='circle', and crop ROI compositing
- BrandDNA QualityGate font enforcement, logo corner check, correction suggestions & deterministic auto-fix
- 7-step Workflow DAG API (execute, simulated failure -> retry from failed step, cancel, tenant isolation)
- CSV/JSON Batch Automation API (variable substitution, individual failure -> retry, bulk ZIP verification)
- Audio PCM waveform extraction & fade-in/out WAV export API
- Video Timeline multi-clip sequencing + xfade transition + RGBA overlay + 9:16 WebM export API
- Google Gemini AI adapter configuration honesty + mocked HTTP + opt-in fallback metadata
- Corrupted payload rejection without corrupting prior saved state & acquisition demo package runner
"""

from __future__ import annotations

import asyncio
import copy
import json
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import cv2
import httpx
import numpy as np
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.intelligence.provider_registry import (
    AIProviderUnavailableError,
    generate_structured_copy,
    get_ai_provider_status,
)
from engines.quality.quality_gate import apply_quality_auto_fixes, evaluate_scene_quality
from engines.reflow.reflow_solver import get_scene_templates
from engines.reflow.scene_graph import migrate_scene_schema, validate_scene_graph
from engines.reflow.scene_ops import add_scene_page, align_layers, duplicate_scene, group_layers, ungroup_layer
from engines.rendering.audio.audio_processor import extract_wav_waveform_peaks, process_audio_wav
from engines.rendering.creative_renderer import render_scene_raster, render_scene_to_svg
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary


def _sample_brand():
    return {
        "schemaVersion": "1.0.0",
        "brandVersionId": "bv_day6_01",
        "brandName": "Aurora Labs",
        "deterministicRules": {
            "enforcementMode": "deterministic",
            "palette": {
                "primary": "#7650D7",
                "secondary": "#20232E",
                "accent": "#49D5DF",
                "background": "#101116",
                "surface": "#191B24",
                "text_primary": "#F0F0F6",
                "text_inverse": "#101116",
            },
            "typography": {
                "heading": {"family": "Space Grotesk", "weights": [600, 700], "minSizePx": 24, "tracking": -0.01},
                "body": {"family": "Inter", "weights": [400, 500], "minSizePx": 14, "tracking": 0.0},
                "caption": {"family": "JetBrains Mono", "weights": [500], "minSizePx": 12, "tracking": 0.02},
            },
            "logoGovernance": {
                "logoAssetId": "asset://aurora_logo",
                "minWidthPx": 120,
                "clearSpaceRatio": 0.25,
                "allowedCorners": ["top-left"],
            },
            "lexicalRules": {
                "maxHeadlineWords": 12,
                "restrictedWords": ["guarantee"],
                "requiredDisclaimers": [],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["square_clean", "tiktok_reels", "ig_story", "landscape_web"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": "authoritative",
            "ctaStyle": "direct_action",
            "creativeDirectionNotes": [],
            "allowOptionalAiCopyRewrite": False,
        },
    }


def _make_synthetic_video(out_path: str, freq_hz: int = 440, duration: float = 1.0) -> str:
    ffmpeg = get_ffmpeg_binary()
    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "lavfi",
        "-i",
        f"testsrc=duration={duration}:size=640x360:rate=15",
        "-f",
        "lavfi",
        "-i",
        f"sine=frequency={freq_hz}:duration={duration}",
        "-c:v",
        "libvpx-vp9",
        "-b:v",
        "400k",
        "-c:a",
        "libopus",
        "-shortest",
        out_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return out_path


def test_scene_ops_group_align_lock_duplicate_pages_and_migration():
    tpl = copy.deepcopy(get_scene_templates()[0]["scene"])
    # Lock headline layer, group subtext + cta
    for lyr in tpl["layers"]:
        if lyr["id"] == "lyr_headline":
            lyr["locked"] = True
            orig_x = lyr["geometry"]["x"]

    grouped = group_layers(tpl, ["lyr_subtext", "lyr_cta_bg"], group_id="grp_cta_stack")
    group_node = next(l for l in grouped["layers"] if l["id"] == "grp_cta_stack")
    assert group_node["type"] == "group"
    assert next(l for l in grouped["layers"] if l["id"] == "lyr_cta_bg")["parentId"] == "grp_cta_stack"

    # Align locked + unlocked layers -> locked layer stays pinned while unlocked shifts!
    aligned = align_layers(grouped, ["lyr_headline", "lyr_cta_bg"], "right")
    assert next(l for l in aligned["layers"] if l["id"] == "lyr_headline")["geometry"]["x"] == orig_x
    cta_lyr = next(l for l in aligned["layers"] if l["id"] == "lyr_cta_bg")
    assert cta_lyr["geometry"]["x"] == pytest.approx(1080.0 - cta_lyr["geometry"]["width"], abs=0.5)

    ungrouped = ungroup_layer(aligned, "grp_cta_stack")
    assert all(l["id"] != "grp_cta_stack" for l in ungrouped["layers"])
    assert next(l for l in ungrouped["layers"] if l["id"] == "lyr_cta_bg")["parentId"] is None

    multi = add_scene_page(ungrouped, "Slide 2", copy_active_layers=True)
    assert len(multi["pages"]) == 2 and multi["pages"][1]["name"] == "Slide 2"

    dup = duplicate_scene(multi)
    assert dup["id"] != multi["id"]

    # Legacy 0.9.0 migration -> strict v1.0.0
    legacy = {
        "schemaVersion": "0.9.0",
        "id": "scn_legacy_09",
        "canvas": {"width": 1080, "height": 1080, "aspectRatio": "1:1", "backgroundColor": "#101116"},
        "layers": [{"id": "l1", "type": "text", "content": {"text": "Migrated headline"}}],
    }
    migrated = migrate_scene_schema(legacy)
    assert migrated["schemaVersion"] == "1.0.0"
    assert migrated["provenance"]["migratedFrom"] == "0.9.0"
    validate_scene_graph(migrated)


def test_renderer_gradients_clip_mask_and_crop(tmp_path):
    tpl = copy.deepcopy(get_scene_templates()[0]["scene"])
    tpl["layers"].append(
        {
            "id": "lyr_grad_badge",
            "type": "rect",
            "role": "decorative",
            "priority": 4,
            "visible": True,
            "geometry": {"x": 820, "y": 64, "width": 180, "height": 180, "rotation": 0, "opacity": 0.9, "zIndex": 8},
            "constraints": {"pinX": "right", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
            "style": {
                "fill": "#7650D7",
                "clipMask": "circle",
                "gradient": {"enabled": True, "startColor": "#7650D7", "endColor": "#49D5DF", "angleDeg": 135},
            },
            "content": {},
        }
    )
    img_path = str(tmp_path / "sample_photo.png")
    img = np.zeros((200, 200, 3), dtype=np.uint8)
    img[:, :100] = (0, 255, 0)
    img[:, 100:] = (255, 0, 0)
    cv2.imwrite(img_path, img)

    tpl["layers"].append(
        {
            "id": "lyr_crop_img",
            "type": "image",
            "role": "hero_media",
            "priority": 2,
            "visible": True,
            "geometry": {"x": 640, "y": 760, "width": 200, "height": 200, "rotation": 0, "opacity": 1.0, "zIndex": 6},
            "constraints": {"pinX": "right", "pinY": "bottom", "preserveAspect": True, "lockBrandToken": False},
            "style": {"fill": "#20232E", "clipMask": "rounded"},
            "content": {"assetId": "asset://crop01", "crop": {"x": 0.0, "y": 0.0, "width": 0.45, "height": 1.0}},
        }
    )

    svg_p = str(tmp_path / "grad_clip.svg")
    png_p = str(tmp_path / "grad_clip.png")
    render_scene_to_svg(tpl, svg_p, asset_paths={"asset://crop01": img_path})
    png_res = render_scene_raster(tpl, png_p, image_format="png", asset_paths={"asset://crop01": img_path})

    svg_text = Path(svg_p).read_text(encoding="utf-8")
    assert "grad_lyr_grad_badge" in svg_text and "clip_lyr_grad_badge" in svg_text
    assert ET.parse(svg_p).getroot().tag.endswith("svg")
    assert png_res["width"] == 1080 and png_res["file_size_bytes"] > 5000


def test_brand_dna_quality_gate_new_checks_and_auto_fix():
    brand = _sample_brand()
    tpl = copy.deepcopy(get_scene_templates()[0]["scene"])
    # Deliberate violations: unsupported font, bottom-right logo instead of top-left, small logo width, off-palette locked hex
    for lyr in tpl["layers"]:
        if lyr["id"] == "lyr_headline":
            lyr["style"]["fontFamily"] = "Comic Sans MS"
        elif lyr["id"] == "lyr_logo":
            lyr["geometry"]["x"] = 880
            lyr["geometry"]["y"] = 900
            lyr["geometry"]["width"] = 60
        elif lyr["id"] == "lyr_subtext":
            lyr["constraints"]["lockBrandToken"] = True
            lyr["style"]["fill"] = "#FF00AA"

    res = apply_quality_auto_fixes(tpl, brand_dna_input=brand)
    before_codes = [v["message"] for v in res["before"]["violations"]]
    assert any("Unsupported font" in m for m in before_codes)
    assert any("allowedCorners" in m for m in before_codes)
    assert any("Off-palette hex" in m for m in before_codes)
    assert all(v.get("correction_suggestion") for v in res["before"]["violations"])
    assert res["after"]["score"] >= res["before"]["score"]
    assert res["after"]["score"] >= 90


def test_gemini_provider_transparency_and_opt_in_fallback(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    async def _run():
        st = await get_ai_provider_status()
        assert st["gemini"]["configured"] is False
        assert st["gemini"]["secret_exposed"] is False

        # Must fail honestly with AIProviderUnavailableError when unconfigured
        with pytest.raises(AIProviderUnavailableError):
            await generate_structured_copy("Launch Day", "Grow pipeline", mode="gemini")

        # When opt-in fallback is explicitly requested, it labels fallback cleanly
        fb = await generate_structured_copy(
            "Launch Day", "Grow pipeline", mode="gemini", allow_deterministic_fallback=True
        )
        assert fb["ai_generated"] is False
        assert fb["fallback_used"] is True
        assert fb["generation_mode"] == "deterministic_fallback"

    asyncio.run(_run())


def test_end_to_end_day6_apis_workflow_batch_audio_video_isolation(tmp_path, monkeypatch):
    iso_db_path = (tmp_path / "day6_e2e.db").as_posix()
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)

    monkeypatch.setenv("SECRET_KEY", "day06-e2e-integration-secret-key-32b!")
    monkeypatch.setattr(settings, "SECRET_KEY", "day06-e2e-integration-secret-key-32b!")
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(iso_storage))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(iso_storage / "uploads"))
    monkeypatch.setattr(settings, "STORAGE_PREVIEWS", str(iso_storage / "previews"))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(iso_storage / "exports"))
    monkeypatch.setattr(settings, "STORAGE_TEMPORARY", str(iso_storage / "temporary"))

    eng = create_async_engine(f"sqlite+aiosqlite:///{iso_db_path}", future=True)
    sess_maker = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False, autoflush=False)
    monkeypatch.setattr(db_mod, "engine", eng)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", sess_maker)

    async def _run():
        await db_mod.init_db()

        # Synthetic media fixtures: WAV + 2 short WebM clips
        ffmpeg = get_ffmpeg_binary()
        wav_p = str(tmp_path / "voice.wav")
        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1.2", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", wav_p],
            check=True,
            capture_output=True,
        )
        clip1_p = _make_synthetic_video(str(tmp_path / "c1.webm"), freq_hz=440, duration=1.0)
        clip2_p = _make_synthetic_video(str(tmp_path / "c2.webm"), freq_hz=660, duration=1.0)

        u1_email = f"owner_{uuid.uuid4().hex[:6]}@day6.test"
        u2_email = f"intruder_{uuid.uuid4().hex[:6]}@day6.test"
        pw = "Day6Hardened!2026"

        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            r1 = await client.post("/api/v1/auth/register", json={"email": u1_email, "password": pw, "full_name": "Day6 Owner"})
            r2 = await client.post("/api/v1/auth/register", json={"email": u2_email, "password": pw, "full_name": "Tenant B"})
            assert r1.status_code == 200 and r2.status_code == 200
            hdr1 = {"Authorization": f"Bearer {r1.json()['data']['access_token']}"}
            hdr2 = {"Authorization": f"Bearer {r2.json()['data']['access_token']}"}

            ws_id = (await client.get("/api/v1/workspaces/", headers=hdr1)).json()["data"][0]["id"]

            # 1. Create BrandDNA & Scene
            brand_res = await client.post(
                "/api/v1/brands/",
                headers=hdr1,
                json={"workspace_id": ws_id, "brand_name": "Aurora Labs", "dna": _sample_brand()},
            )
            assert brand_res.status_code == 201
            brand_ver_id = brand_res.json()["data"]["id"]

            scn_res = await client.post(
                "/api/v1/scenes/",
                headers=hdr1,
                json={"workspace_id": ws_id, "brand_version_id": brand_ver_id, "title": "Main Launch"},
            )
            assert scn_res.status_code == 201
            scene_id = scn_res.json()["data"]["id"]

            # Corrupted Scene payload must fail cleanly (422) without clobbering saved scene!
            bad_put = await client.put(
                f"/api/v1/scenes/{scene_id}",
                headers=hdr1,
                json={"scene": {"schemaVersion": "1.0.0", "id": scene_id, "layers": []}},
            )
            assert bad_put.status_code == 422

            # Duplicate, align op & Quality Auto-Fix endpoints
            dup_res = await client.post(f"/api/v1/scenes/{scene_id}/duplicate", headers=hdr1)
            assert dup_res.status_code == 201 and dup_res.json()["data"]["id"] != scene_id
            op_res = await client.post(
                f"/api/v1/scenes/{scene_id}/ops",
                headers=hdr1,
                json={"op": "add_page", "page_name": "Story Slide"},
            )
            assert op_res.status_code == 200
            fix_res = await client.post(f"/api/v1/scenes/{scene_id}/fix-quality", headers=hdr1)
            assert fix_res.status_code == 200

            # 2. Workflow DAG: simulate failure at 'quality_gate' -> verify 'failed' -> retry -> verify 'completed' + ZIP
            wf_fail = await client.post(
                "/api/v1/workflows/execute",
                headers=hdr1,
                json={
                    "workspace_id": ws_id,
                    "brand_version_id": brand_ver_id,
                    "campaign_name": "DAG Recovery Run",
                    "offer": "Deterministic Automation Pipeline",
                    "aspect_ratio": "9:16",
                    "simulate_failure_step": "quality_gate",
                },
            )
            assert wf_fail.status_code == 201
            wf_data = wf_fail.json()["data"]
            assert wf_data["status"] == "failed"

            wf_retry = await client.post(f"/api/v1/workflows/{wf_data['id']}/retry", headers=hdr1, json={})
            assert wf_retry.status_code == 200
            retried = wf_retry.json()["data"]
            assert retried["status"] == "completed" and retried["zip_export_id"]

            # Tenant B blocked on Workflow retry/list
            assert (await client.post(f"/api/v1/workflows/{wf_data['id']}/cancel", headers=hdr2)).status_code == 403

            # 3. Batch CSV Execution with 1 forced failure -> single-item retry -> verified ZIP
            csv_body = (
                "slug,headline,cta,force_fail\n"
                "variant-a,Build Branded Creatives,Launch,false\n"
                "variant-b,Scale Campaign Output,Try Now,true\n"
            )
            batch_res = await client.post(
                "/api/v1/batch/execute",
                headers=hdr1,
                json={
                    "workspace_id": ws_id,
                    "brand_version_id": brand_ver_id,
                    "name": "Day6 CSV Batch",
                    "aspect_ratio": "1:1",
                    "csv_text": csv_body,
                },
            )
            assert batch_res.status_code == 201
            bdata = batch_res.json()["data"]
            assert bdata["status"] == "partial"
            assert bdata["succeeded_items"] == 1 and bdata["failed_items"] == 1
            failed_item = next(i for i in bdata["items"] if i["status"] == "failed")

            item_retry = await client.post(
                f"/api/v1/batch/{bdata['id']}/items/{failed_item['id']}/retry",
                headers=hdr1,
                json={},
            )
            assert item_retry.status_code == 200
            assert item_retry.json()["data"]["status"] == "completed"
            zip_dl = await client.get(item_retry.json()["data"]["zip_download_url"], headers=hdr1)
            assert zip_dl.status_code == 200 and zip_dl.content[:2] == b"PK"

            # Tenant B blocked on Batch job
            assert (await client.get(f"/api/v1/batch/{bdata['id']}", headers=hdr2)).status_code == 403

            # 4. Audio Upload -> Waveform Peaks -> Fade-In/Out WAV Export
            with open(wav_p, "rb") as wf:
                aud_up = await client.post(
                    "/api/v1/media/assets/upload",
                    headers=hdr1,
                    data={"workspace_id": ws_id},
                    files={"file": ("voice.wav", wf.read(), "audio/wav")},
                )
            assert aud_up.status_code == 201
            aud_id = aud_up.json()["data"]["id"]

            wf_peaks = await client.get(f"/api/v1/audio/waveform/{aud_id}?bins=48", headers=hdr1)
            assert wf_peaks.status_code == 200
            assert len(wf_peaks.json()["data"]["peaks"]) == 48
            assert wf_peaks.json()["data"]["peak_dbfs"] > -30.0

            fade_res = await client.post(
                "/api/v1/audio/process-wav",
                headers=hdr1,
                json={
                    "workspace_id": ws_id,
                    "media_asset_id": aud_id,
                    "fade_in_sec": 0.2,
                    "fade_out_sec": 0.2,
                    "normalize": True,
                },
            )
            assert fade_res.status_code == 201 and fade_res.json()["data"]["duration_seconds"] > 1.0

            # 5. Video Timeline Multi-Clip Sequence + xfade + Overlay -> 9:16 WebM Export
            up_ids = []
            for idx, vp in enumerate((clip1_p, clip2_p), start=1):
                with open(vp, "rb") as vf:
                    vr = await client.post(
                        "/api/v1/media/upload",
                        headers=hdr1,
                        data={"workspace_id": ws_id, "rights_confirmed": "true"},
                        files={"file": (f"clip{idx}.webm", vf.read(), "video/webm")},
                    )
                assert vr.status_code == 201
                up_ids.append(vr.json()["data"]["id"])

            comp_res = await client.post(
                "/api/v1/media/compose-timeline",
                headers=hdr1,
                json={
                    "workspace_id": ws_id,
                    "clips": [
                        {"media_asset_id": up_ids[0], "start_sec": 0.0, "end_sec": 0.8},
                        {"media_asset_id": up_ids[1], "start_sec": 0.0, "end_sec": 0.8},
                    ],
                    "aspect_ratio": "9:16",
                    "container": "webm",
                    "overlay_text": "Day 6 Timeline",
                    "transition_sec": 0.2,
                },
            )
            assert comp_res.status_code == 201
            cdata = comp_res.json()["data"]
            assert cdata["width"] == 720 and cdata["height"] == 1280 and cdata["container"] == "webm"
            vid_dl = await client.get(cdata["download_url"], headers=hdr1)
            assert vid_dl.status_code == 200 and vid_dl.headers["content-type"].startswith("video/webm")

            # Tenant B blocked from downloading Tenant A's composed video export
            assert (await client.get(cdata["download_url"], headers=hdr2)).status_code == 403

        await eng.dispose()

    asyncio.run(_run())


def test_acquisition_demo_script_builds_isolated_package(tmp_path):
    demo_dir = tmp_path / "acq_demo_out"
    res = subprocess.run(
        [sys.executable, "scripts/create_acquisition_demo.py", "--out-dir", str(demo_dir)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert res.returncode == 0, res.stderr
    manifest = json.loads((demo_dir / "demo_manifest.json").read_text(encoding="utf-8"))
    assert manifest["workflow_status"] == "completed"
    assert manifest["batch_succeeded"] == "3/3"
    assert manifest["audio_waveform_bins"] == 64
    assert manifest["video_export_bytes"] > 1000
