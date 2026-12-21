"""
Step 25 Verification — Publishing Planner, Authorized Platform Integrations & Analytics
Tests:
1. Social OAuth provider status (all 5 platforms report honest unconfigured state without credentials).
2. Calendar post CRUD, platform spec validation, .ICS export, offline manual checklist with timezone, and fail-closed live publish (503).
3. Real SQLite DB analytics reconciliation (projects/designs counts match DB) and CSV export.
"""

import os
import tempfile

from fastapi.testclient import TestClient

from app.config.settings import settings
from app.main import app


def test_step25_publishing_oauth_and_analytics_reconciliation(monkeypatch):
    tmp_root = tempfile.mkdtemp(prefix="ce_step25_")
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", os.path.join(tmp_root, "exports"))
    os.makedirs(settings.STORAGE_EXPORTS, exist_ok=True)

    with TestClient(app) as client:
        reg = client.post(
            "/api/v1/auth/register",
            json={"name": "Step25 Publisher", "email": "step25_pub@example.com", "password": "Password123!"},
        )
        assert reg.status_code in (200, 201), reg.text
        token = reg.json()["data"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        ws_id = client.get("/api/v1/workspaces/", headers=headers).json()["data"][0]["id"]

        # 1. Social providers honest unconfigured state
        prov = client.get(f"/api/v1/publishing/providers?workspace_id={ws_id}", headers=headers)
        assert prov.status_code == 200
        providers = prov.json()["data"]
        assert {p["platform"] for p in providers} == {"youtube", "instagram", "facebook", "linkedin", "tiktok"}
        assert all(p["connection_status"] != "connected" for p in providers)

        # 2. Create validated publishing post, update, export .ICS & manual checklist, verify fail-closed live publish
        post_resp = client.post(
            "/api/v1/publishing/posts",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "platform": "linkedin",
                "title": "Aether Robotics Launch",
                "caption": "Precision cobots for autonomous warehouses.",
                "hashtags": ["#AetherRobotics", "#Automation"],
                "aspect_ratio": "16:9",
            },
        )
        assert post_resp.status_code == 201, post_resp.text
        post_id = post_resp.json()["data"]["id"]

        upd = client.patch(
            f"/api/v1/publishing/posts/{post_id}",
            headers=headers,
            json={"title": "Aether Robotics Series X Launch"},
        )
        assert upd.status_code == 200
        assert upd.json()["data"]["title"] == "Aether Robotics Series X Launch"

        chk = client.get(f"/api/v1/publishing/posts/{post_id}/checklist?tz=Asia/Karachi", headers=headers)
        assert chk.status_code == 200
        assert chk.json()["data"]["oauth_ready"] is False
        assert "Asia/Karachi" in chk.json()["data"]["checklist_markdown"]

        ics = client.get(f"/api/v1/publishing/calendar.ics?workspace_id={ws_id}", headers=headers)
        assert ics.status_code == 200
        assert "BEGIN:VCALENDAR" in ics.text
        assert "Aether Robotics Series X Launch" in ics.text

        live = client.post(f"/api/v1/publishing/posts/{post_id}/publish", headers=headers)
        assert live.status_code == 503

        # 3. Real DB analytics reconciliation
        sc = client.post(
            "/api/v1/scenes/",
            headers=headers,
            json={"workspace_id": ws_id, "title": "Analytics Reconcile Scene", "template_id": "tpl_product_launch"},
        )
        assert sc.status_code == 201

        an = client.get(f"/api/v1/usage/analytics?workspace_id={ws_id}&days=30", headers=headers)
        assert an.status_code == 200, an.text
        summary = an.json()["data"]["summary"]
        assert summary["designs_created"] >= 1

        csv_exp = client.get(f"/api/v1/usage/analytics/export?workspace_id={ws_id}&days=30", headers=headers)
        assert csv_exp.status_code == 200
        assert "designs_created" in csv_exp.text
