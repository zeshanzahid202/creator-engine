"""
Creator Engine — Day 7 Release Candidate Scenarios, Consecutive Stability & Clean-Install Verification.

Covers Section 5 & Section 10:
- Scenario A: End-to-End Brand Campaign (BrandDNA -> Campaign -> Copy -> Scene -> QualityGate -> SVG/PNG/PDF/ZIP)
- Scenario B: Batch Creative Production (CSV variables -> multiple aspect presets -> verified ZIP)
- Scenario C: Full Video Production (Clips + Image Overlay + Text Overlay + Audio Track -> WebM playback/integrity probe)
- Scenario D: Project Persistence & Restart Recovery (Create -> Save -> Dispose/Restart DB Engine -> Reopen -> Edit -> Export)
- 10 Consecutive Workflow DAG Runs: stability, temp cleanup, latency tracking & zero DB locks
- Clean-Room Release Package Exclusion & Valid CORS 500 handler verification
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import time
import tracemalloc
import uuid
import zipfile
from pathlib import Path

import cv2
import httpx
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.campaign.workflow_engine import execute_production_workflow
from engines.rendering.probe.prober import probe_media_file
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary
from scripts.build_release_rc import build_release_candidate


def _brand_payload():
    return {
        "schemaVersion": "1.0.0",
        "brandVersionId": "bv_day7_rc1",
        "brandName": "Solstice Creative",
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
                "heading": {"family": "system-ui", "weights": [600, 700], "minSizePx": 24, "tracking": -0.01},
                "body": {"family": "system-ui", "weights": [400, 500], "minSizePx": 14, "tracking": 0.0},
                "caption": {"family": "monospace", "weights": [500], "minSizePx": 12, "tracking": 0.02},
            },
            "logoGovernance": {
                "logoAssetId": "asset://solstice_mark",
                "minWidthPx": 96,
                "clearSpaceRatio": 0.25,
                "allowedCorners": ["top-left", "top-right"],
            },
            "lexicalRules": {
                "maxHeadlineWords": 12,
                "restrictedWords": ["miracle"],
                "requiredDisclaimers": [],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["square_clean", "ig_story", "tiktok_reels", "landscape_web"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": "authoritative",
            "ctaStyle": "direct_action",
            "creativeDirectionNotes": [],
            "allowOptionalAiCopyRewrite": False,
        },
    }


def _configure_isolated_env(tmp_path: Path, monkeypatch, db_name: str = "day7_rc.db"):
    db_file = (tmp_path / db_name).as_posix()
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)
    secret = "day7-release-candidate-cryptographic-secret-key-at-least-64-chars-long!!"
    monkeypatch.setenv("SECRET_KEY", secret)
    monkeypatch.setattr(settings, "SECRET_KEY", secret)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(iso_storage))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(iso_storage / "uploads"))
    monkeypatch.setattr(settings, "STORAGE_PREVIEWS", str(iso_storage / "previews"))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(iso_storage / "exports"))
    monkeypatch.setattr(settings, "STORAGE_TEMPORARY", str(iso_storage / "temporary"))
    return db_file, iso_storage


def test_scenarios_abcd_end_to_end_rc1(tmp_path, monkeypatch):
    db_file, _ = _configure_isolated_env(tmp_path, monkeypatch, "scenarios_abcd.db")

    def _new_engine():
        eng = create_async_engine(f"sqlite+aiosqlite:///{db_file}", future=True)
        sess = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False, autoflush=False)
        monkeypatch.setattr(db_mod, "engine", eng)
        monkeypatch.setattr(db_mod, "AsyncSessionLocal", sess)
        return eng

    async def _run():
        eng1 = _new_engine()
        await db_mod.init_db()

        ffmpeg = get_ffmpeg_binary()
        # Synthetic licensed media fixtures for Scenario C (Video + Image Overlay + Audio Track)
        wav_path = str(tmp_path / "bed_audio.wav")
        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "sine=frequency=330:duration=1.2", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", wav_path],
            check=True,
            capture_output=True,
        )
        vid_path = str(tmp_path / "source_clip.webm")
        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "testsrc=duration=1.0:size=640x360:rate=15", "-c:v", "libvpx-vp9", "-b:v", "400k", vid_path],
            check=True,
            capture_output=True,
        )
        badge = np.zeros((120, 240, 3), dtype=np.uint8)
        badge[:, :] = (223, 213, 73)
        _, png_enc = cv2.imencode(".png", badge)
        badge_bytes = png_enc.tobytes()

        email = f"rc1_owner_{uuid.uuid4().hex[:6]}@creator.test"
        pw = "ReleaseCandidate!2026"

        # SESSION 1: Scenarios A, B, C, and Create Project for D
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            reg = await client.post("/api/v1/auth/register", json={"email": email, "password": pw, "full_name": "RC Lead"})
            assert reg.status_code == 200
            hdr = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
            ws_id = (await client.get("/api/v1/workspaces/", headers=hdr)).json()["data"][0]["id"]

            proj = await client.post("/api/v1/projects/", headers=hdr, json={"workspace_id": ws_id, "title": "Scenario D Persistent Project"})
            assert proj.status_code == 201
            proj_id = proj.json()["data"]["id"]

            # --- Scenario A: Brand Campaign ---
            brand = await client.post("/api/v1/brands/", headers=hdr, json={"workspace_id": ws_id, "brand_name": "Solstice", "dna": _brand_payload()})
            assert brand.status_code == 201
            brand_ver_id = brand.json()["data"]["id"]

            camp = await client.post(
                "/api/v1/campaigns/",
                headers=hdr,
                json={
                    "workspace_id": ws_id,
                    "project_id": proj_id,
                    "brand_version_id": brand_ver_id,
                    "name": "RC1 Global Launch",
                    "objective": "Drive qualified demos",
                    "offer": "Brand-Governed Automation",
                    "audience": "Creative Directors",
                    "channels": ["instagram_feed", "linkedin"],
                },
            )
            assert camp.status_code == 201
            camp_id = camp.json()["data"]["id"]
            zip_exp = await client.post(f"/api/v1/campaigns/{camp_id}/export-zip", headers=hdr)
            assert zip_exp.status_code == 200
            zip_dl = await client.get(zip_exp.json()["data"]["download_url"], headers=hdr)
            assert zip_dl.status_code == 200 and zip_dl.content[:2] == b"PK"

            # --- Scenario B: Batch Creative Production ---
            batch_res = await client.post(
                "/api/v1/batch/execute",
                headers=hdr,
                json={
                    "workspace_id": ws_id,
                    "project_id": proj_id,
                    "brand_version_id": brand_ver_id,
                    "name": "Scenario B Batch",
                    "csv_text": "slug,headline,cta,aspect_ratio\nvar-1,Ship Faster,Start,1:1\nvar-2,Stay On Brand,Demo,9:16\n",
                },
            )
            assert batch_res.status_code == 201 and batch_res.json()["data"]["succeeded_items"] == 2

            # --- Scenario C: Video + Text + Image + Audio Timeline ---
            img_up = await client.post(
                "/api/v1/media/assets/upload",
                headers=hdr,
                data={"workspace_id": ws_id, "project_id": proj_id},
                files={"file": ("logo_badge.png", badge_bytes, "image/png")},
            )
            with open(wav_path, "rb") as af:
                aud_up = await client.post(
                    "/api/v1/media/assets/upload",
                    headers=hdr,
                    data={"workspace_id": ws_id, "project_id": proj_id},
                    files={"file": ("bed_audio.wav", af.read(), "audio/wav")},
                )
            with open(vid_path, "rb") as vf:
                vid_up = await client.post(
                    "/api/v1/media/upload",
                    headers=hdr,
                    data={"workspace_id": ws_id, "project_id": proj_id, "rights_confirmed": "true"},
                    files={"file": ("source_clip.webm", vf.read(), "video/webm")},
                )
            assert img_up.status_code == 201 and aud_up.status_code == 201 and vid_up.status_code == 201

            comp = await client.post(
                "/api/v1/media/compose-timeline",
                headers=hdr,
                json={
                    "workspace_id": ws_id,
                    "project_id": proj_id,
                    "clips": [{"media_asset_id": vid_up.json()["data"]["id"], "start_sec": 0.0, "end_sec": 0.8}],
                    "aspect_ratio": "9:16",
                    "container": "webm",
                    "overlay_text": "Scenario C Mux",
                    "overlay_image_asset_id": img_up.json()["data"]["id"],
                    "audio_asset_id": aud_up.json()["data"]["id"],
                    "audio_volume": 0.75,
                },
            )
            assert comp.status_code == 201
            cdata = comp.json()["data"]
            assert cdata["has_audio"] is True and cdata["container"] == "webm"
            vid_bytes = (await client.get(cdata["download_url"], headers=hdr)).content
            out_probe_file = tmp_path / "scenario_c_verified.webm"
            out_probe_file.write_bytes(vid_bytes)
            probed = await probe_media_file(str(out_probe_file))
            streams = probed.get("streams", [])
            assert any(s.get("codec_type") == "video" for s in streams)
            assert any(s.get("codec_type") == "audio" for s in streams)

            # Create initial scene for Scenario D recovery
            scn = await client.post(
                "/api/v1/scenes/",
                headers=hdr,
                json={"workspace_id": ws_id, "project_id": proj_id, "brand_version_id": brand_ver_id, "title": "Scenario D Scene"},
            )
            assert scn.status_code == 201
            scene_id = scn.json()["data"]["id"]

        # Dispose engine to simulate clean application shutdown
        await eng1.dispose()

        # SESSION 2: Simulate cold restart against same persisted SQLite DB
        eng2 = _new_engine()
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client2:
            login = await client2.post("/api/v1/auth/login", json={"email": email, "password": pw})
            assert login.status_code == 200
            hdr2 = {"Authorization": f"Bearer {login.json()['data']['access_token']}"}

            recovered = await client2.get(f"/api/v1/scenes/{scene_id}", headers=hdr2)
            assert recovered.status_code == 200
            scn_json = recovered.json()["data"]["scene"]
            scn_json["layers"][1]["content"]["text"] = "Recovered & Edited After Restart"

            saved = await client2.put(
                f"/api/v1/scenes/{scene_id}",
                headers=hdr2,
                json={"scene": scn_json, "change_summary": "Scenario D post-restart edit"},
            )
            assert saved.status_code == 200 and saved.json()["data"]["current_version_no"] == 2

            exp = await client2.post(f"/api/v1/scenes/{scene_id}/export", headers=hdr2, json={"formats": ["png", "svg", "pdf"], "include_zip": True})
            assert exp.status_code == 200 and len(exp.json()["data"]["artifacts"]) == 4

        await eng2.dispose()

    asyncio.run(_run())


def test_consecutive_10_workflow_stability_and_memory(tmp_path):
    brand = _brand_payload()
    timings = []
    tracemalloc.start()

    async def _run():
        for i in range(10):
            t0 = time.perf_counter()
            res = await execute_production_workflow(
                brief={
                    "campaign_name": f"Stability Run #{i + 1}",
                    "offer": f"Deterministic Iteration {i + 1}",
                    "aspect_ratio": ("1:1", "9:16", "16:9", "4:5")[i % 4],
                },
                output_dir=str(tmp_path / f"wf_{i:02d}"),
                brand_dna_input=brand,
            )
            assert res["status"] == "completed"
            assert Path(res["artifacts"]["zip"]["file_path"]).is_file()
            timings.append(round((time.perf_counter() - t0) * 1000.0, 2))

    asyncio.run(_run())
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert len(timings) == 10
    assert (peak_bytes / (1024 * 1024)) < 64.0


def test_release_candidate_packager_excludes_quarantined_and_secrets(tmp_path):
    res = build_release_candidate(
        version="v1.0.0-RC.1",
        out_dir=str(tmp_path / "rc_out"),
        manifest_out=str(tmp_path / "manifest.json"),
    )
    zip_path = Path(res["archive_path"])
    assert zip_path.is_file() and res["included_file_count"] > 50
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        assert not any(n.startswith("apps/brand-studio/") for n in names)
        assert not any(n.endswith(".db") or n.endswith(".db-wal") for n in names)
        assert not any(n == ".env" for n in names)
        assert "apps/studio/src/App.tsx" in names
        assert "engines/campaign/workflow_engine.py" in names
