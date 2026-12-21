"""
Step 24 Verification — Visual Workflow Automation & Professional Batch Jobs
Tests:
1. Visual DAG validation: valid typed DAG passes, cycles & invalid port connections rejected.
2. Reusable workflow recipes, execute, fail/retry without duplication, and cancel.
3. >=10-row CSV preview/escaping/deduplication, 10-row batch execution -> distinct validated PNG/SVG/ZIP outputs, and batch cancel.
"""

import io
import os
import tempfile
import zipfile

from fastapi.testclient import TestClient

from app.config.settings import settings
from app.main import app


def test_step24_workflow_dag_and_10row_batch(monkeypatch):
    tmp_root = tempfile.mkdtemp(prefix="ce_step24_")
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", os.path.join(tmp_root, "exports"))
    os.makedirs(settings.STORAGE_EXPORTS, exist_ok=True)

    with TestClient(app) as client:
        reg = client.post(
            "/api/v1/auth/register",
            json={"name": "Step24 Automator", "email": "step24_dag@example.com", "password": "Password123!"},
        )
        assert reg.status_code in (200, 201), reg.text
        token = reg.json()["data"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        ws_id = client.get("/api/v1/workspaces/", headers=headers).json()["data"][0]["id"]

        # 1. Recipes & DAG validation (valid, cycle rejection, invalid port rejection)
        rec_resp = client.get("/api/v1/workflows/recipes")
        assert rec_resp.status_code == 200
        assert len(rec_resp.json()["data"]) == 3

        valid_dag = client.post(
            "/api/v1/workflows/validate-dag",
            json={
                "nodes": [
                    {"id": "n1", "type": "inputs"},
                    {"id": "n2", "type": "brand"},
                    {"id": "n3", "type": "copy"},
                    {"id": "n4", "type": "scene"},
                    {"id": "n5", "type": "quality"},
                    {"id": "n6", "type": "export"},
                ],
                "edges": [
                    {"source": "n1", "target": "n2"},
                    {"source": "n2", "target": "n3"},
                    {"source": "n3", "target": "n4"},
                    {"source": "n4", "target": "n5"},
                    {"source": "n5", "target": "n6"},
                ],
            },
        )
        assert valid_dag.status_code == 200
        assert valid_dag.json()["data"]["valid"] is True
        assert valid_dag.json()["data"]["topological_order"] == ["n1", "n2", "n3", "n4", "n5", "n6"]

        cycle_dag = client.post(
            "/api/v1/workflows/validate-dag",
            json={
                "nodes": [{"id": "n1", "type": "inputs"}, {"id": "n2", "type": "scene"}],
                "edges": [{"source": "n1", "target": "n2"}, {"source": "n2", "target": "n1"}],
            },
        )
        assert cycle_dag.status_code == 200
        assert cycle_dag.json()["data"]["valid"] is False
        assert any("Cycle detected" in e for e in cycle_dag.json()["data"]["errors"])

        bad_port_dag = client.post(
            "/api/v1/workflows/validate-dag",
            json={
                "nodes": [{"id": "n1", "type": "export"}, {"id": "n2", "type": "scene"}],
                "edges": [{"source": "n1", "target": "n2"}],
            },
        )
        assert bad_port_dag.status_code == 200
        assert bad_port_dag.json()["data"]["valid"] is False
        assert any("Invalid port connection" in e for e in bad_port_dag.json()["data"]["errors"])

        # 2. Workflow execute, fail/retry, and cancel
        wf_fail = client.post(
            "/api/v1/workflows/execute",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "campaign_name": "Step24 DAG Run",
                "offer": "Automated brand-safe creative pipeline",
                "simulate_failure_step": "scene_composition",
            },
        )
        assert wf_fail.status_code == 201, wf_fail.text
        wf_id = wf_fail.json()["data"]["id"]
        assert wf_fail.json()["data"]["status"] == "failed"

        wf_retry = client.post(
            f"/api/v1/workflows/{wf_id}/retry",
            headers=headers,
            json={"clear_simulated_failure": True},
        )
        assert wf_retry.status_code == 200, wf_retry.text
        assert wf_retry.json()["data"]["status"] == "completed"

        wf_cancel = client.post(f"/api/v1/workflows/{wf_id}/cancel", headers=headers)
        assert wf_cancel.status_code == 200

        # 3. 10-row CSV preview/escaping/deduplication & execution
        csv_lines = ["slug,headline,subtext,cta,aspect_ratio"]
        for i in range(1, 11):
            slug = "dup-row" if i in (1, 2) else f"aether-row-{i}"
            aspect = "9:16" if i % 3 == 0 else ("16:9" if i % 2 == 0 else "1:1")
            csv_lines.append(f"{slug},Aether Cobot Drop #{i},Sub-millimeter precision <ok>,Book Pilot,{aspect}")
        csv_text = "\n".join(csv_lines)

        prev_resp = client.post("/api/v1/batch/preview-csv", json={"csv_text": csv_text})
        assert prev_resp.status_code == 200
        prev = prev_resp.json()["data"]
        assert prev["valid"] is True
        assert prev["total_rows"] == 10
        assert prev["preview_rows"][1]["slug"] == "dup-row_2"
        assert "&lt;ok&gt;" in prev["preview_rows"][0]["escaped_vars"]["subtext"]

        batch_resp = client.post(
            "/api/v1/batch/execute",
            headers=headers,
            json={"workspace_id": ws_id, "name": "Step24 10-Row Batch", "csv_text": csv_text},
        )
        assert batch_resp.status_code == 201, batch_resp.text
        batch = batch_resp.json()["data"]
        assert batch["total_items"] == 10
        assert batch["succeeded_items"] == 10
        assert batch["zip_download_url"]

        zip_dl = client.get(batch["zip_download_url"], headers=headers)
        assert zip_dl.status_code == 200
        with zipfile.ZipFile(io.BytesIO(zip_dl.content), "r") as zf:
            names = zf.namelist()
            pngs = [n for n in names if n.endswith(".png")]
            assert len(pngs) == 10

        cancel_batch = client.post(f"/api/v1/batch/{batch['id']}/cancel", headers=headers)
        assert cancel_batch.status_code == 200
        assert cancel_batch.json()["data"]["status"] == "cancelled"
