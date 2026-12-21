"""
Step 27 Verification — Developer Platform (OpenAPI Coverage, Python/TS SDK, CLI, Signed Webhooks & Extensions)
"""

import os
import sys
import tempfile

import httpx
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath("packages/python-sdk"))

from app.config.settings import settings
from app.main import app
from creator_engine_sdk import CreatorEnginePythonClient, verify_webhook_signature
from creator_engine_sdk.cli import main as cli_main


def test_step27_developer_platform_webhooks_extensions_sdk_cli(monkeypatch):
    tmp_root = tempfile.mkdtemp(prefix="ce_step27_")
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", os.path.join(tmp_root, "exports"))
    os.makedirs(settings.STORAGE_EXPORTS, exist_ok=True)

    with TestClient(app) as client:
        # 1. OpenAPI coverage inventory
        cov = client.get("/api/v1/developer/openapi-coverage")
        assert cov.status_code == 200
        assert cov.json()["data"]["total_operations"] >= 80

        # 2. Extension manifest validation (safe vs forbidden vs untrusted enabled)
        ex = client.get("/api/v1/developer/extensions/examples")
        assert ex.status_code == 200
        assert len(ex.json()["data"]) >= 1

        ok_ext = client.post(
            "/api/v1/developer/extensions/validate",
            json={
                "id": "ext.aether.preset",
                "version": "1.0.0",
                "name": "Aether Preset",
                "capabilities": ["export.preset", "scene.read"],
                "enabled": False,
                "trusted": False,
            },
        )
        assert ok_ext.status_code == 200 and ok_ext.json()["data"]["valid"] is True

        bad_ext = client.post(
            "/api/v1/developer/extensions/validate",
            json={
                "id": "ext.bad.shell",
                "version": "1.0.0",
                "name": "Unsafe Shell",
                "capabilities": ["shell.exec"],
                "enabled": True,
                "trusted": False,
            },
        )
        assert bad_ext.status_code == 200 and bad_ext.json()["data"]["valid"] is False
        assert len(bad_ext.json()["data"]["errors"]) >= 2

        # 3. Signed Webhooks: SSRF block, register, offline signed dispatch, signature verify, idempotency, revoke
        reg = client.post(
            "/api/v1/auth/register",
            json={"name": "Step27 Dev", "email": "step27_dev@example.com", "password": "Password123!"},
        )
        assert reg.status_code in (200, 201), reg.text
        token = reg.json()["data"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        ws_id = client.get("/api/v1/workspaces/", headers=headers).json()["data"][0]["id"]

        assert client.post(
            "/api/v1/developer/webhooks",
            headers=headers,
            json={"workspace_id": ws_id, "url": "http://127.0.0.1:9000/hook"},
        ).status_code == 400
        assert client.post(
            "/api/v1/developer/webhooks",
            headers=headers,
            json={"workspace_id": ws_id, "url": "http://169.254.169.254/latest/meta-data"},
        ).status_code == 400

        wh = client.post(
            "/api/v1/developer/webhooks",
            headers=headers,
            json={"workspace_id": ws_id, "url": "https://example.com/creator-engine-webhook"},
        )
        assert wh.status_code == 201, wh.text
        hook_id = wh.json()["data"]["id"]
        secret = wh.json()["data"]["signing_secret_once"]

        disp1 = client.post(
            f"/api/v1/developer/webhooks/{hook_id}/test-dispatch",
            headers=headers,
            json={"event_type": "scene.exported", "payload": {"scene_id": "scn_123"}, "idempotency_key": "idem_27_1"},
        )
        assert disp1.status_code == 200
        d1 = disp1.json()["data"]
        assert d1["offline_mode"] is True
        assert d1["dispatched"] is False
        assert verify_webhook_signature(secret, d1["timestamp"], d1["body_json"].encode("utf-8"), d1["signature"]) is True
        assert verify_webhook_signature(secret, d1["timestamp"], b'{"tampered":true}', d1["signature"]) is False

        # Idempotency deduplication
        disp2 = client.post(
            f"/api/v1/developer/webhooks/{hook_id}/test-dispatch",
            headers=headers,
            json={"event_type": "scene.exported", "payload": {"scene_id": "scn_123"}, "idempotency_key": "idem_27_1"},
        )
        assert disp2.status_code == 200 and disp2.json()["data"]["deduplicated"] is True

        # CLI webhook-verify check (valid -> 0, invalid -> 2)
        monkeypatch.setenv("CREATOR_ENGINE_WEBHOOK_SECRET", secret)
        assert cli_main(["--json", "webhook-verify", "--timestamp", d1["timestamp"], "--body", d1["body_json"], "--signature", d1["signature"]]) == 0
        assert cli_main(["--json", "webhook-verify", "--timestamp", d1["timestamp"], "--body", d1["body_json"], "--signature", "sha256=deadbeef"]) == 2

        # Revoke webhook
        rev = client.delete(f"/api/v1/developer/webhooks/{hook_id}", headers=headers)
        assert rev.status_code == 200 and rev.json()["data"]["revoked"] is True

        # 4. Headless Python SDK workflow (no UI)
        py_sdk = CreatorEnginePythonClient(base_url="http://testserver/api/v1", token=token, http_client=client)
        scn = py_sdk.create_scene(ws_id, "Headless SDK Scene", template_id="tpl_product_launch")
        png_bytes = py_sdk.export_scene(scn["id"], fmt="png")
        assert len(png_bytes) > 1000
