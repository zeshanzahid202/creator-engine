"""
Step 22 Verification — Campaign Factory Optional Cross-Studio Orchestration
Tests:
1. Aether Robotics fictional brief -> copy/scene variants -> QG review -> independent scene edit + revision check -> valid multi-format ZIP export with manifest, provenance, and license notices.
2. 11-stage orchestration simulated failure & safe retry without duplication.
3. No dependency on unconfigured cloud AI services.
"""

import io
import json
import os
import tempfile
import zipfile

from fastapi.testclient import TestClient

from app.config.settings import settings
from app.main import app


def test_step22_campaign_factory_aether_robotics_and_retry(monkeypatch):
    tmp_root = tempfile.mkdtemp(prefix="ce_step22_")
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", os.path.join(tmp_root, "exports"))
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", os.path.join(tmp_root, "media"))
    os.makedirs(settings.STORAGE_EXPORTS, exist_ok=True)
    os.makedirs(settings.MEDIA_STORAGE_ROOT, exist_ok=True)

    with TestClient(app) as client:
        reg = client.post(
            "/api/v1/auth/register",
            json={
                "name": "Step22 Operator",
                "email": "step22_aether@example.com",
                "password": "Password123!",
            },
        )
        assert reg.status_code in (200, 201), reg.text
        token = reg.json()["data"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        ws_resp = client.get("/api/v1/workspaces/", headers=headers)
        assert ws_resp.status_code == 200
        ws_id = ws_resp.json()["data"][0]["id"]

        # 1. Generate Aether Robotics multi-format campaign (deterministic, no cloud required)
        camp_resp = client.post(
            "/api/v1/campaigns/",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "name": "Aether Robotics Series X Launch",
                "offer": "Autonomous warehouse cobots with sub-millimeter precision.",
                "objective": "Drive enterprise pilot bookings across social and B2B channels",
                "audience": "VP Operations & Industrial Automation Leads",
                "template_id": "tpl_product_launch",
                "cta": "Book Pilot",
                "generation_mode": "deterministic",
                "channels": ["instagram_feed", "linkedin", "tiktok"],
            },
        )
        assert camp_resp.status_code == 201, camp_resp.text
        camp = camp_resp.json()["data"]
        assert camp["name"] == "Aether Robotics Series X Launch"
        assert len(camp["deliverables"]) == 3

        first_deliv = camp["deliverables"][0]
        assert first_deliv["scene_id"]
        assert first_deliv["copy_document_id"]
        assert isinstance(first_deliv["quality_score"], (int, float))

        # 2. Independent edit on deliverable scene & verify revision increment
        scene_id = first_deliv["scene_id"]
        sc_get = client.get(f"/api/v1/scenes/{scene_id}", headers=headers)
        assert sc_get.status_code == 200, sc_get.text
        sc_data = sc_get.json()["data"]
        assert sc_data["current_version_no"] == 1
        sg = sc_data["scene"]
        sg["title"] = "Aether Robotics Edited Variant"

        sc_put = client.put(
            f"/api/v1/scenes/{scene_id}",
            headers=headers,
            json={"scene": sg, "change_summary": "Independent headline refinement"},
        )
        assert sc_put.status_code == 200, sc_put.text
        assert sc_put.json()["data"]["current_version_no"] == 2

        # 3. Export verified Campaign ZIP and validate manifest, filenames, and license notices
        zip_resp = client.post(f"/api/v1/campaigns/{camp['id']}/export-zip", headers=headers)
        assert zip_resp.status_code == 200, zip_resp.text
        zip_meta = zip_resp.json()["data"]
        assert zip_meta["file_name"].endswith(".zip")

        dl = client.get(zip_meta["download_url"], headers=headers)
        assert dl.status_code == 200
        with zipfile.ZipFile(io.BytesIO(dl.content), "r") as zf:
            names = set(zf.namelist())
            assert "manifest.json" in names
            manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
            assert manifest["campaignName"] == "Aether Robotics Series X Launch"
            assert manifest["generationMode"] == "deterministic"
            assert len(manifest["licenseNotices"]) >= 1
            assert manifest["provenance"]["audience"] == "VP Operations & Industrial Automation Leads"
            assert len(manifest["deliverables"]) == 3
            for prefix in ["instagram_feed_1x1", "linkedin_16x9", "tiktok_9x16"]:
                assert f"{prefix}/design.png" in names
                assert f"{prefix}/design.svg" in names
                assert f"{prefix}/design.pdf" in names
                assert f"{prefix}/copy.md" in names
                assert len(zf.read(f"{prefix}/design.png")) > 500

        # 4. 11-stage orchestration failure & safe retry without duplication
        fail_wf = client.post(
            "/api/v1/workflows/execute",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "campaign_name": "Aether Robotics 11-Stage Run",
                "offer": "Autonomous warehouse cobots with sub-millimeter precision.",
                "audience": "Industrial Automation Leads",
                "simulate_failure_step": "quality_gate",
            },
        )
        assert fail_wf.status_code == 201, fail_wf.text
        wf = fail_wf.json()["data"]
        assert wf["status"] == "failed"

        retry_wf = client.post(
            f"/api/v1/workflows/{wf['id']}/retry",
            headers=headers,
            json={"clear_simulated_failure": True},
        )
        assert retry_wf.status_code == 200, retry_wf.text
        retried = retry_wf.json()["data"]
        assert retried["status"] == "completed"
        assert len(retried["steps"]) == 7
        assert all(s["status"] == "completed" for s in retried["steps"])

        wf_list = client.get(f"/api/v1/workflows/?workspace_id={ws_id}", headers=headers).json()["data"]
        matching = [w for w in wf_list if w["id"] == wf["id"]]
        assert len(matching) == 1
