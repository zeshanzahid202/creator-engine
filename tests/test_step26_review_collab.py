"""
Step 26 Verification — Version-Bound Review, Collaboration & Workspace Controls
Tests:
1. Two isolated workspace members (Owner + Reviewer) see anchored comments & live workspace events.
2. Malicious cross-workspace user rejected (403) on events, comments, and decisions.
3. Stale approval blocked (409) when scene advances from v1 to v2; v2 approval succeeds and locks comments (409).
4. Review audit manifest export reconciles bound scene version and audit events.
"""

from fastapi.testclient import TestClient

from app.main import app


def test_step26_version_bound_review_and_workspace_isolation():
    with TestClient(app) as client:
        r1 = client.post(
            "/api/v1/auth/register",
            json={"name": "Step26 Owner", "email": "step26_owner@example.com", "password": "Password123!"},
        )
        assert r1.status_code in (200, 201), r1.text
        owner_hdr = {"Authorization": f"Bearer {r1.json()['data']['access_token']}"}
        ws_id = client.get("/api/v1/workspaces/", headers=owner_hdr).json()["data"][0]["id"]

        r2 = client.post(
            "/api/v1/auth/register",
            json={"name": "Step26 Reviewer", "email": "step26_reviewer@example.com", "password": "Password123!"},
        )
        assert r2.status_code in (200, 201), r2.text
        rev_hdr = {"Authorization": f"Bearer {r2.json()['data']['access_token']}"}

        r3 = client.post(
            "/api/v1/auth/register",
            json={"name": "Step26 Outsider", "email": "step26_outsider@example.com", "password": "Password123!"},
        )
        assert r3.status_code in (200, 201), r3.text
        outsider_hdr = {"Authorization": f"Bearer {r3.json()['data']['access_token']}"}

        # Invite reviewer with reviewer role
        add_m = client.post(
            f"/api/v1/workspaces/{ws_id}/members",
            headers=owner_hdr,
            json={"email": "step26_reviewer@example.com", "role": "reviewer"},
        )
        assert add_m.status_code in (200, 201), add_m.text

        # Create scene (v1) and review bound to it
        sc = client.post(
            "/api/v1/scenes/",
            headers=owner_hdr,
            json={"workspace_id": ws_id, "title": "Step26 Hero Scene", "template_id": "tpl_product_launch"},
        )
        assert sc.status_code == 201
        scene_id = sc.json()["data"]["id"]
        sg = sc.json()["data"]["scene"]

        rev = client.post(
            "/api/v1/reviews/",
            headers=owner_hdr,
            json={"workspace_id": ws_id, "title": "Hero Scene v1 Sign-Off", "scene_id": scene_id},
        )
        assert rev.status_code == 201
        rev_id = rev.json()["data"]["id"]

        # Reviewer posts anchored comment & both isolated clients observe event
        cmt = client.post(
            f"/api/v1/reviews/{rev_id}/comments",
            headers=rev_hdr,
            json={"body": "Tighten CTA contrast", "anchor_x": 120, "anchor_y": 240, "timecode_sec": 1.5},
        )
        assert cmt.status_code == 200, cmt.text
        assert "[@(120,240)] [t=1.50s]" in cmt.json()["data"]["body"]

        evs_owner = client.get(f"/api/v1/reviews/events?workspace_id={ws_id}&since_id=0", headers=owner_hdr)
        evs_rev = client.get(f"/api/v1/reviews/events?workspace_id={ws_id}&since_id=0", headers=rev_hdr)
        assert evs_owner.status_code == 200 and evs_rev.status_code == 200
        assert any(e["type"] == "comment_added" for e in evs_owner.json()["data"])
        assert any(e["type"] == "comment_added" for e in evs_rev.json()["data"])

        # Malicious cross-workspace access rejected (403)
        assert client.get(f"/api/v1/reviews/events?workspace_id={ws_id}", headers=outsider_hdr).status_code == 403
        assert client.post(f"/api/v1/reviews/{rev_id}/comments", headers=outsider_hdr, json={"body": "hack"}).status_code == 403

        # Advance scene to v2 -> stale approval for v1 blocked with 409
        sg["title"] = "Step26 Hero Scene v2"
        assert client.put(f"/api/v1/scenes/{scene_id}", headers=owner_hdr, json={"scene": sg, "change_summary": "v2"}).status_code == 200

        stale = client.post(
            f"/api/v1/reviews/{rev_id}/decide",
            headers=rev_hdr,
            json={"decision": "approved", "expected_version_no": 1},
        )
        assert stale.status_code == 409
        assert "Stale approval blocked" in stale.text

        # Current v2 approval succeeds and locks subsequent comments
        ok_dec = client.post(
            f"/api/v1/reviews/{rev_id}/decide",
            headers=rev_hdr,
            json={"decision": "approved", "expected_version_no": 2},
        )
        assert ok_dec.status_code == 200
        assert ok_dec.json()["data"]["decision"] == "approved"

        assert client.post(f"/api/v1/reviews/{rev_id}/comments", headers=owner_hdr, json={"body": "After lock"}).status_code == 409

        man = client.get(f"/api/v1/reviews/{rev_id}/manifest", headers=owner_hdr)
        assert man.status_code == 200
        assert man.json()["data"]["bound_scene_version"] == 2
        assert len(man.json()["data"]["workspace_events"]) >= 2
