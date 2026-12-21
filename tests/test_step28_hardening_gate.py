"""
Step 28 Verification — Hardening, Security, SBOM & Clean-Room Release Gate
"""

import json
import os
import tempfile

import pytest
from fastapi.testclient import TestClient

from app.core.storage_security import resolve_safe_storage_path
from app.main import app
from engines.security.guards import redact_secrets


def test_step28_security_sbom_and_clean_room_gate():
    # 1. Path traversal / symlink escape rejection
    root = tempfile.mkdtemp(prefix="ce_sec28_")
    with pytest.raises(ValueError):
        resolve_safe_storage_path(root, "../../etc/passwd")
    with pytest.raises(ValueError):
        resolve_safe_storage_path(root, "../outside_secret.txt")

    # 2. Secret redaction
    sample = "Authorization: Bearer sk-testsecret1234567890abcdef and whsec_abcdef1234567890"
    redacted = redact_secrets(sample)
    assert "sk-testsecret1234567890abcdef" not in redacted

    # 3. SBOM & License gate files exist
    assert os.path.isfile("docs/sbom/python_packages.json")
    sbom = json.loads(open("docs/sbom/python_packages.json", encoding="utf-8").read())
    assert len(sbom) >= 50
    assert os.path.isfile("docs/LICENSE_AND_REDISTRIBUTION_GATE.md")

    # 4. Quarantined folder excluded from Studio dist & Python SDK
    assert not os.path.exists("apps/studio/dist/_quarantine")
    assert not os.path.exists("packages/python-sdk/_quarantine")

    # 5. Auth (401) & Cross-workspace IDOR (403) checks
    with TestClient(app) as client:
        assert client.get("/api/v1/workspaces/").status_code == 401
        r1 = client.post("/api/v1/auth/register", json={"name": "Sec A", "email": "sec28_a@example.com", "password": "Password123!"})
        r2 = client.post("/api/v1/auth/register", json={"name": "Sec B", "email": "sec28_b@example.com", "password": "Password123!"})
        h1 = {"Authorization": f"Bearer {r1.json()['data']['access_token']}"}
        h2 = {"Authorization": f"Bearer {r2.json()['data']['access_token']}"}
        ws1 = client.get("/api/v1/workspaces/", headers=h1).json()["data"][0]["id"]
        assert client.get(f"/api/v1/projects/?workspace_id={ws1}", headers=h2).status_code == 403
