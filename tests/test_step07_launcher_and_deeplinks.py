"""Step 07 Project Lifecycle (.ceproj Export/Import Round-Trip) & Independent Entry Tests."""

from __future__ import annotations

import asyncio
import uuid

import httpx
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app


def test_ceproj_export_import_and_project_lifecycle(tmp_path, monkeypatch):
    db_file = tmp_path / "step07_ceproj.db"
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)
    secret = "step07-launcher-test-secret-key-at-least-64-characters-long-12345"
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
            reg = await client.post("/api/v1/auth/register", json={"email": f"s7_{uuid.uuid4().hex[:6]}@example.com", "password": "Step07Password!2026", "full_name": "Launcher Lead"})
            hdr = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
            ws_id = (await client.get("/api/v1/workspaces/", headers=hdr)).json()["data"][0]["id"]

            # Create -> rename -> duplicate -> archive -> restore
            p_res = await client.post("/api/v1/projects/", headers=hdr, json={"workspace_id": ws_id, "title": "Original Launch"})
            assert p_res.status_code == 201
            pid = p_res.json()["data"]["id"]

            ren = await client.patch(f"/api/v1/projects/{pid}", headers=hdr, json={"title": "Renamed Launch"})
            assert ren.status_code == 200 and ren.json()["data"]["title"] == "Renamed Launch"

            dup = await client.post(f"/api/v1/projects/{pid}/duplicate", headers=hdr)
            assert dup.status_code == 201 and dup.json()["data"]["id"] != pid

            arch = await client.post(f"/api/v1/projects/{pid}/archive", headers=hdr)
            assert arch.status_code == 200 and arch.json()["data"]["status"] == "archived"

            rest = await client.post(f"/api/v1/projects/{pid}/restore", headers=hdr)
            assert rest.status_code == 200 and rest.json()["data"]["status"] == "draft"

            # Export .ceproj and import back
            exp = await client.get(f"/api/v1/projects/{pid}/export?format=ceproj", headers=hdr)
            assert exp.status_code == 200
            bundle = exp.json()
            assert bundle["project"]["title"] == "Renamed Launch"

            imp = await client.post("/api/v1/projects/import", headers=hdr, json={"workspace_id": ws_id, "bundle": bundle})
            assert imp.status_code == 201
            assert "Renamed Launch" in imp.json()["data"]["title"]
        await eng.dispose()

    asyncio.run(_run())
