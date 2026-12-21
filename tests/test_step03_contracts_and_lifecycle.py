"""Step 03 Contract, Module Manifest, Storage Checksum & Durable Job Lifecycle Tests."""

from __future__ import annotations

import asyncio
import json
import uuid

import httpx
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.core.storage_security import compute_file_sha256, resolve_safe_storage_path
from app.main import app
from engines.shared_contracts import CREATOR_MODULE_MANIFEST, MODULE_MANIFEST_VERSION


def test_module_manifest_contract_and_endpoint():
    assert MODULE_MANIFEST_VERSION == "1.0.0"
    assert len(CREATOR_MODULE_MANIFEST) == 17
    ids = [m["id"] for m in CREATOR_MODULE_MANIFEST]
    routes = [m["route"] for m in CREATOR_MODULE_MANIFEST]
    assert len(set(ids)) == 17
    assert len(set(routes)) == 17
    assert "design" in ids and "video" in ids and "integrations" in ids

    async def _run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            r = await client.get("/api/v1/modules/manifest")
            assert r.status_code == 200
            body = r.json()
            assert body["version"] == MODULE_MANIFEST_VERSION
            assert len(body["modules"]) == 17

    asyncio.run(_run())


def test_storage_sha256_and_containment(tmp_path):
    sample = tmp_path / "artifact.bin"
    sample.write_bytes(b"creator-engine-step03-checksum")
    digest = compute_file_sha256(str(sample))
    assert len(digest) == 64
    safe = resolve_safe_storage_path(str(tmp_path), "artifact.bin")
    assert safe.endswith("artifact.bin")


def test_durable_job_cancel_reopen_retry_and_rbac(tmp_path, monkeypatch):
    db_file = tmp_path / "step03_jobs.db"
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)
    secret = "step03-contract-test-secret-key-at-least-64-characters-long-12345"
    monkeypatch.setenv("SECRET_KEY", secret)
    monkeypatch.setattr(settings, "SECRET_KEY", secret)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(iso_storage))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(iso_storage / "uploads"))
    monkeypatch.setattr(settings, "STORAGE_PREVIEWS", str(iso_storage / "previews"))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(iso_storage / "exports"))
    monkeypatch.setattr(settings, "STORAGE_TEMPORARY", str(iso_storage / "temporary"))

    eng = create_async_engine(f"sqlite+aiosqlite:///{db_file}", future=True)
    sess = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False, autoflush=False)
    monkeypatch.setattr(db_mod, "engine", eng)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", sess)

    async def _run():
        await db_mod.init_db()
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            # Register Tenant A and Tenant B
            r_a = await client.post("/api/v1/auth/register", json={"email": f"s3a_{uuid.uuid4().hex[:6]}@example.com", "password": "Step03Password!2026", "full_name": "Tenant A"})
            r_b = await client.post("/api/v1/auth/register", json={"email": f"s3b_{uuid.uuid4().hex[:6]}@example.com", "password": "Step03Password!2026", "full_name": "Tenant B"})
            hdr_a = {"Authorization": f"Bearer {r_a.json()['data']['access_token']}"}
            hdr_b = {"Authorization": f"Bearer {r_b.json()['data']['access_token']}"}

            ws_a = (await client.get("/api/v1/workspaces/", headers=hdr_a)).json()["data"][0]["id"]
            proj = (await client.post("/api/v1/projects/", headers=hdr_a, json={"workspace_id": ws_a, "title": "Step 03 Independent Project"})).json()["data"]

            # Upload a valid minimal PNG asset so we can create an export job
            import cv2, numpy as np
            png_path = tmp_path / "seed.png"
            cv2.imwrite(str(png_path), np.zeros((32, 32, 3), dtype=np.uint8))
            up = await client.post(
                "/api/v1/media/assets/upload",
                headers=hdr_a,
                data={"workspace_id": ws_a, "project_id": proj["id"], "rights_confirmed": "true"},
                files={"file": ("seed.png", png_path.read_bytes(), "image/png")},
            )
            assert up.status_code == 201
            asset_id = up.json()["data"]["id"]

            # Create job
            jb = await client.post("/api/v1/exports/", headers=hdr_a, json={"media_asset_id": asset_id, "project_id": proj["id"], "resolution": "720x1280", "quality": "balanced", "target_platform": "tiktok"})
            assert jb.status_code == 201
            job_id = jb.json()["data"]["id"]

            # Cancel job and verify persisted cancelled state
            can = await client.post(f"/api/v1/jobs/{job_id}/cancel", headers=hdr_a)
            assert can.status_code == 200 and can.json()["data"]["status"] == "cancelled"
            reopened = await client.get(f"/api/v1/jobs/{job_id}", headers=hdr_a)
            assert reopened.status_code == 200 and reopened.json()["data"]["status"] == "cancelled"

            # Tenant B blocked
            assert (await client.post(f"/api/v1/jobs/{job_id}/retry", headers=hdr_b)).status_code == 403

            # Retry cancelled job -> waiting (attempt 2), then idempotent retry while waiting
            ret1 = await client.post(f"/api/v1/jobs/{job_id}/retry", headers=hdr_a)
            assert ret1.status_code == 200 and ret1.json()["data"]["status"] == "waiting" and ret1.json()["data"]["attempt_count"] == 2
            ret_idem = await client.post(f"/api/v1/jobs/{job_id}/retry", headers=hdr_a)
            assert ret_idem.status_code == 200 and ret_idem.json()["data"]["attempt_count"] == 2

            # Recover stale endpoint returns 0 when none are processing
            rec = await client.post(f"/api/v1/jobs/recover-stale?workspace_id={ws_a}", headers=hdr_a)
            assert rec.status_code == 200 and rec.json()["data"]["recovered_count"] == 0
        await eng.dispose()

    asyncio.run(_run())
