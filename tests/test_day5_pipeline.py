"""
Creator Engine — Day 5 Comprehensive Functional Pipeline, Rendering, Audio, AI & Persistence Tests
Exercises real isolated SQLite databases, engine pipelines, binary export verification,
cross-tenant isolation, and application restart recovery at PKR 0.
"""

import asyncio
import copy
import json
import os
import subprocess
import uuid
import xml.etree.ElementTree as ET
import zipfile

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
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import get_scene_templates, reflow_scene_graph
from engines.rendering.audio.audio_processor import (
    extract_audio_wav,
    mix_audio_wav,
    probe_wav_metadata,
    process_audio_wav,
)
from engines.rendering.creative_renderer import (
    build_creative_zip_package,
    render_scene_raster,
    render_scene_to_pdf,
    render_scene_to_svg,
)
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary


def _sample_brand_dna():
    return {
        "schemaVersion": "1.0.0",
        "brandVersionId": "bv_day5_01",
        "brandName": "Nordic Forge",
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
                "heading": {"family": "system-ui", "weights": [700], "minSizePx": 24, "tracking": -0.02},
                "body": {"family": "system-ui", "weights": [400], "minSizePx": 14, "tracking": 0.0},
                "caption": {"family": "monospace", "weights": [500], "minSizePx": 12, "tracking": 0.02},
            },
            "logoGovernance": {
                "logoAssetId": "asset://logo_nf",
                "minWidthPx": 96,
                "clearSpaceRatio": 0.25,
                "allowedCorners": ["top-left", "top-right"],
            },
            "lexicalRules": {
                "maxHeadlineWords": 12,
                "restrictedWords": ["guaranteed", "miracle"],
                "requiredDisclaimers": ["Verified brand terms."],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["tiktok_reels", "ig_story", "square_clean", "landscape_web"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": "authoritative",
            "ctaStyle": "direct_action",
            "creativeDirectionNotes": ["Keep margins crisp."],
            "allowOptionalAiCopyRewrite": False,
        },
    }


def test_reflow_solver_and_quality_gate_rule_detection():
    templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
    base_scene = copy.deepcopy(templates["tpl_social_promo"])
    brand = _sample_brand_dna()

    for aspect, exp_w, exp_h in [("9:16", 1080, 1920), ("16:9", 1920, 1080), ("4:5", 1080, 1350)]:
        reflowed = reflow_scene_graph(base_scene, target_aspect=aspect, brand_dna_input=brand)
        assert reflowed["canvas"]["width"] == exp_w
        assert reflowed["canvas"]["height"] == exp_h
        qg = evaluate_scene_quality(reflowed, brand_dna_input=brand)
        assert qg["passed"] is True
        assert qg["score"] >= 85

    # Inject deterministic QualityGate violations
    broken = copy.deepcopy(templates["tpl_product_launch"])
    # 1. Collision + Out-of-bounds
    broken["layers"][2]["geometry"] = {"x": -40, "y": 180, "width": 1200, "height": 220, "rotation": 0, "opacity": 1.0, "zIndex": 3}
    # 2. Restricted word
    broken["layers"][2]["content"]["text"] = "Our guaranteed miracle tool"
    # 3. Low contrast text vs #101116 background
    broken["layers"][3]["style"]["fill"] = "#15161D"

    qg_bad = evaluate_scene_quality(broken, brand_dna_input=brand)
    codes = {v["code"] for v in qg_bad["violations"]}
    assert qg_bad["passed"] is False
    assert {"QG-01", "QG-02", "QG-05", "QG-06"}.issubset(codes)


def test_creative_renderer_svg_png_jpeg_pdf_and_zip(tmp_path):
    templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
    scene = copy.deepcopy(templates["tpl_social_promo"])
    brand = _sample_brand_dna()

    # Attach a real synthetic image asset for hero_media compositing
    hero_png = str(tmp_path / "hero_asset.png")
    img_buf = np.zeros((240, 480, 3), dtype=np.uint8)
    img_buf[:, :] = (223, 213, 73)
    cv2.imwrite(hero_png, img_buf)
    scene["layers"][0]["content"]["assetId"] = "asset://hero_01"
    asset_map = {"asset://hero_01": hero_png}

    svg_p = str(tmp_path / "out.svg")
    png_p = str(tmp_path / "out.png")
    jpg_p = str(tmp_path / "out.jpg")
    pdf_p = str(tmp_path / "out.pdf")
    zip_p = str(tmp_path / "pack.zip")

    svg_res = render_scene_to_svg(scene, svg_p, brand_dna_input=brand, asset_paths=asset_map)
    png_res = render_scene_raster(scene, png_p, image_format="png", brand_dna_input=brand, asset_paths=asset_map)
    jpg_res = render_scene_raster(scene, jpg_p, image_format="jpeg", brand_dna_input=brand, asset_paths=asset_map)
    pdf_res = render_scene_to_pdf(scene, pdf_p, brand_dna_input=brand, asset_paths=asset_map)

    assert ET.parse(svg_p).getroot().tag.endswith("svg")
    with open(png_p, "rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n"
    with open(jpg_p, "rb") as f:
        assert f.read(3) == b"\xff\xd8\xff"
    with open(pdf_p, "rb") as f:
        pdf_bytes = f.read()
        assert pdf_bytes.startswith(b"%PDF-1.4") and b"%%EOF" in pdf_bytes[-32:]
    assert png_res["width"] == 1080 and jpg_res["height"] == 1080 and pdf_res["file_size_bytes"] > 1000 and svg_res["file_size_bytes"] > 500

    zip_res = build_creative_zip_package(
        zip_p,
        files={"design.svg": svg_p, "design.png": png_p, "design.jpg": jpg_p, "design.pdf": pdf_p},
        manifest={"test": True},
    )
    assert zip_res["entry_count"] == 5
    with zipfile.ZipFile(zip_p, "r") as zf:
        assert zf.testzip() is None
        assert "manifest.json" in zf.namelist()


def test_audio_processor_wav_extract_process_and_mix(tmp_path):
    ffmpeg = get_ffmpeg_binary()
    src_mp4 = str(tmp_path / "voice_sample.mp4")
    bgm_wav = str(tmp_path / "bgm.wav")
    subprocess.run(
        [
            ffmpeg, "-y",
            "-f", "lavfi", "-i", "color=c=black:s=320x240:d=1.5",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=1.5",
            "-c:v", "libopenh264", "-b:v", "400k", "-c:a", "aac", src_mp4,
        ],
        check=True,
        capture_output=True,
    )
    subprocess.run(
        [ffmpeg, "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=1.5", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", bgm_wav],
        check=True,
        capture_output=True,
    )

    async def _run():
        ext_wav = str(tmp_path / "extracted.wav")
        meta1 = await extract_audio_wav(src_mp4, ext_wav)
        assert meta1["format"] == "wav" and meta1["sample_rate"] == 44100 and meta1["duration_seconds"] >= 1.4

        trimmed_wav = str(tmp_path / "trimmed.wav")
        meta2 = await process_audio_wav(ext_wav, trimmed_wav, trim_start=0.2, trim_end=1.0, gain_db=2.0, highpass_hz=80)
        assert 0.7 <= meta2["duration_seconds"] <= 0.9

        mixed_wav = str(tmp_path / "mixed.wav")
        meta3 = await mix_audio_wav(trimmed_wav, bgm_wav, mixed_wav, primary_volume=1.0, secondary_volume=0.2)
        assert meta3["file_size_bytes"] > 1000 and probe_wav_metadata(mixed_wav)["channels"] == 2

    asyncio.run(_run())


def test_ai_provider_honesty_no_fake_fallbacks(monkeypatch):
    monkeypatch.delenv("AI_PROVIDER_API_KEY", raising=False)
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://127.0.0.1:19999")

    async def _run():
        status_info = await get_ai_provider_status()
        assert status_info["deterministic_rule_engine"]["available"] is True
        assert status_info["ollama_local"]["available"] is False
        assert status_info["byok_cloud"]["configured"] is False

        det = await generate_structured_copy("Launch Day", "Acquire users", mode="deterministic")
        assert det["generation_mode"] == "deterministic_rule_engine"
        assert det["ai_generated"] is False

        with pytest.raises(AIProviderUnavailableError):
            await generate_structured_copy("Launch Day", "Acquire users", mode="ollama")

        with pytest.raises(AIProviderUnavailableError):
            await generate_structured_copy("Launch Day", "Acquire users", mode="byok")

    asyncio.run(_run())


def test_end_to_end_creative_pipeline_persistence_and_isolation(tmp_path, monkeypatch):
    iso_db_path = (tmp_path / "day5_e2e.db").as_posix()
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)

    monkeypatch.setenv("SECRET_KEY", "day05-e2e-integration-secret-key-32b!")
    monkeypatch.setattr(settings, "SECRET_KEY", "day05-e2e-integration-secret-key-32b!")
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(iso_storage))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(iso_storage / "uploads"))
    monkeypatch.setattr(settings, "STORAGE_PREVIEWS", str(iso_storage / "previews"))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(iso_storage / "exports"))
    monkeypatch.setattr(settings, "STORAGE_TEMPORARY", str(iso_storage / "temporary"))
    monkeypatch.delenv("AI_PROVIDER_API_KEY", raising=False)

    def _swap_engine():
        eng = create_async_engine(f"sqlite+aiosqlite:///{iso_db_path}", future=True)
        sess_maker = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False, autoflush=False)
        monkeypatch.setattr(db_mod, "engine", eng)
        monkeypatch.setattr(db_mod, "AsyncSessionLocal", sess_maker)
        return eng

    async def _run():
        eng1 = _swap_engine()
        await db_mod.init_db()

        # Synthetic valid PNG + WAV files
        png_bytes_buf = np.zeros((160, 320, 3), dtype=np.uint8)
        png_bytes_buf[:, :] = (118, 80, 215)
        _, png_enc = cv2.imencode(".png", png_bytes_buf)
        png_raw = png_enc.tobytes()

        ffmpeg = get_ffmpeg_binary()
        wav_path = str(tmp_path / "input_tone.wav")
        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "sine=frequency=520:duration=1.2", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", wav_path],
            check=True,
            capture_output=True,
        )
        with open(wav_path, "rb") as wf:
            wav_raw = wf.read()

        user_email = f"creator_{uuid.uuid4().hex[:6]}@studio.test"
        other_email = f"other_{uuid.uuid4().hex[:6]}@studio.test"
        pw = "CreatorEngineDay5!2026"

        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            r1 = await client.post("/api/v1/auth/register", json={"email": user_email, "password": pw, "full_name": "Creator One"})
            r2 = await client.post("/api/v1/auth/register", json={"email": other_email, "password": pw})
            assert r1.status_code == 200 and r2.status_code == 200
            hdr = {"Authorization": f"Bearer {r1.json()['data']['access_token']}"}
            hdr_other = {"Authorization": f"Bearer {r2.json()['data']['access_token']}"}

            ws_id = (await client.get("/api/v1/workspaces/", headers=hdr)).json()["data"][0]["id"]

            # 1. Create Project
            proj_res = await client.post("/api/v1/projects/", json={"workspace_id": ws_id, "title": "Q1 Creative Launch"}, headers=hdr)
            assert proj_res.status_code == 201
            proj_id = proj_res.json()["data"]["id"]

            # 2. Create BrandDNA v1.0 & test compliance checker
            brand_res = await client.post(
                "/api/v1/brands/",
                json={"workspace_id": ws_id, "brand_name": "Vanguard Labs", "restricted_words": ["guaranteed"]},
                headers=hdr,
            )
            assert brand_res.status_code == 201
            bv_id = brand_res.json()["data"]["id"]

            val_bad = await client.post(
                f"/api/v1/brands/{bv_id}/validate-content",
                json={"headline": "Guaranteed 10x results"},
                headers=hdr,
            )
            assert val_bad.status_code == 200 and val_bad.json()["data"]["compliant"] is False

            # 3. Upload verified PNG + reject spoofed EXE PNG + upload WAV
            img_up = await client.post(
                "/api/v1/media/assets/upload",
                data={"workspace_id": ws_id, "project_id": proj_id},
                files={"file": ("hero.png", png_raw, "image/png")},
                headers=hdr,
            )
            assert img_up.status_code == 201
            img_asset_id = img_up.json()["data"]["id"]

            spoof_up = await client.post(
                "/api/v1/media/assets/upload",
                data={"workspace_id": ws_id, "project_id": proj_id},
                files={"file": ("evil.png", b"MZ\x90\x00" + b"X" * 40, "image/png")},
                headers=hdr,
            )
            assert spoof_up.status_code == 400

            wav_up = await client.post(
                "/api/v1/media/assets/upload",
                data={"workspace_id": ws_id, "project_id": proj_id},
                files={"file": ("voiceover.wav", wav_raw, "audio/wav")},
                headers=hdr,
            )
            assert wav_up.status_code == 201
            wav_asset_id = wav_up.json()["data"]["id"]

            # 4. Create Scene -> edit -> Reflow 9:16 -> Export PNG, JPEG, SVG, PDF, ZIP
            scn_res = await client.post(
                "/api/v1/scenes/",
                json={
                    "workspace_id": ws_id,
                    "project_id": proj_id,
                    "brand_version_id": bv_id,
                    "title": "Hero Social Card",
                    "template_id": "tpl_social_promo",
                },
                headers=hdr,
            )
            assert scn_res.status_code == 201
            scn_id = scn_res.json()["data"]["id"]
            scn_json = scn_res.json()["data"]["scene"]
            scn_json["layers"][0]["content"]["assetId"] = f"asset://{img_asset_id}"
            scn_json["layers"][1]["content"]["text"] = "Scale Consistent Brand Assets"

            upd_res = await client.put(f"/api/v1/scenes/{scn_id}", json={"scene": scn_json, "change_summary": "Attached hero image"}, headers=hdr)
            assert upd_res.status_code == 200 and upd_res.json()["data"]["current_version_no"] == 2

            ref_res = await client.post(f"/api/v1/scenes/{scn_id}/reflow", json={"target_aspect": "9:16", "persist": True}, headers=hdr)
            assert ref_res.status_code == 200 and ref_res.json()["data"]["scene"]["canvas"]["aspectRatio"] == "9:16"

            exp_res = await client.post(f"/api/v1/scenes/{scn_id}/export", json={"formats": ["png", "jpeg", "svg", "pdf"], "include_zip": True}, headers=hdr)
            assert exp_res.status_code == 200
            artifacts = exp_res.json()["data"]["artifacts"]
            assert len(artifacts) == 5
            for art in artifacts:
                dl = await client.get(art["download_url"], headers=hdr)
                assert dl.status_code == 200 and len(dl.content) > 200
                if art["format"] == "png":
                    assert dl.content.startswith(b"\x89PNG")
                elif art["format"] == "pdf":
                    assert dl.content.startswith(b"%PDF-1.4")
                elif art["format"] == "zip":
                    assert dl.content.startswith(b"PK\x03\x04")
                # Cross-tenant download blocked
                assert (await client.get(art["download_url"], headers=hdr_other)).status_code == 403

            # 5. Writing Studio deterministic + explicit unavailable AI rejection
            wr_ok = await client.post(
                "/api/v1/writing/generate",
                json={"workspace_id": ws_id, "project_id": proj_id, "brand_version_id": bv_id, "topic": "Launch Showcase", "mode": "deterministic"},
                headers=hdr,
            )
            assert wr_ok.status_code == 201 and wr_ok.json()["data"]["generation_mode"] == "deterministic_rule_engine"
            wr_byok = await client.post(
                "/api/v1/writing/generate",
                json={"workspace_id": ws_id, "topic": "Launch Showcase", "mode": "byok"},
                headers=hdr,
            )
            assert wr_byok.status_code == 503

            # 6. Campaign Factory + ZIP package export
            cmp_res = await client.post(
                "/api/v1/campaigns/",
                json={"workspace_id": ws_id, "project_id": proj_id, "brand_version_id": bv_id, "name": "Q1 Omni", "offer": "Automate Brand Assets", "objective": "Grow pipeline", "channels": ["instagram_feed", "tiktok"]},
                headers=hdr,
            )
            assert cmp_res.status_code == 201 and len(cmp_res.json()["data"]["deliverables"]) == 2
            cmp_id = cmp_res.json()["data"]["id"]

            cmp_zip = await client.post(f"/api/v1/campaigns/{cmp_id}/export-zip", headers=hdr)
            assert cmp_zip.status_code == 200
            dl_zip = await client.get(cmp_zip.json()["data"]["download_url"], headers=hdr)
            assert dl_zip.status_code == 200 and dl_zip.content.startswith(b"PK\x03\x04")

            # 7. Audio Studio WAV processing
            aud_res = await client.post(
                "/api/v1/audio/process-wav",
                json={"workspace_id": ws_id, "media_asset_id": wav_asset_id, "trim_start": 0.1, "trim_end": 0.9, "gain_db": 2.0, "highpass_hz": 80},
                headers=hdr,
            )
            assert aud_res.status_code == 201
            dl_wav = await client.get(aud_res.json()["data"]["download_url"], headers=hdr)
            assert dl_wav.status_code == 200 and dl_wav.content[:4] == b"RIFF"

            # 8. Review & Approval lock workflow
            rev_res = await client.post("/api/v1/reviews/", json={"workspace_id": ws_id, "title": "Final Signoff", "campaign_id": cmp_id}, headers=hdr)
            assert rev_res.status_code == 201
            rev_id = rev_res.json()["data"]["id"]
            assert (await client.post(f"/api/v1/reviews/{rev_id}/comments", json={"body": "Checked typography"}, headers=hdr)).status_code == 200
            assert (await client.post(f"/api/v1/reviews/{rev_id}/decide", json={"decision": "approved"}, headers=hdr)).status_code == 200
            assert (await client.post(f"/api/v1/reviews/{rev_id}/comments", json={"body": "Late edit"}, headers=hdr)).status_code == 409

            # Cross-tenant blocks
            assert (await client.get(f"/api/v1/brands/?workspace_id={ws_id}", headers=hdr_other)).status_code == 403
            assert (await client.get(f"/api/v1/scenes/{scn_id}", headers=hdr_other)).status_code == 403
            assert (await client.get(f"/api/v1/campaigns/?workspace_id={ws_id}", headers=hdr_other)).status_code == 403

        await eng1.dispose()

        # 9. Simulate application restart: new SQLAlchemy engine + fresh HTTP client re-login
        eng2 = _swap_engine()
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client2:
            login_res = await client2.post("/api/v1/auth/login", json={"email": user_email, "password": pw})
            assert login_res.status_code == 200
            hdr2 = {"Authorization": f"Bearer {login_res.json()['data']['access_token']}"}
            assert any(p["id"] == proj_id for p in (await client2.get(f"/api/v1/projects/?workspace_id={ws_id}", headers=hdr2)).json()["data"])
            assert any(s["id"] == scn_id and s["current_version_no"] == 3 for s in (await client2.get(f"/api/v1/scenes/?workspace_id={ws_id}", headers=hdr2)).json()["data"])
            assert any(c["id"] == cmp_id and c["status"] == "exported" for c in (await client2.get(f"/api/v1/campaigns/?workspace_id={ws_id}", headers=hdr2)).json()["data"])
            assert any(r["id"] == rev_id and r["decision"] == "approved" for r in (await client2.get(f"/api/v1/reviews/?workspace_id={ws_id}", headers=hdr2)).json()["data"])
        await eng2.dispose()

    asyncio.run(_run())
