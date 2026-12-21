"""Step 08 Unified Asset Library, Reference-Safe Delete & License Manifest Tests."""

from __future__ import annotations

import asyncio
import uuid

import cv2
import httpx
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app


def test_step08_asset_library_favorites_manifest_and_safe_delete(tmp_path, monkeypatch):
    db_file = tmp_path / "step08_assets.db"
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)
    secret = "step08-asset-library-test-secret-key-at-least-64-characters-long"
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
            reg = await client.post("/api/v1/auth/register", json={"email": f"s8_{uuid.uuid4().hex[:6]}@example.com", "password": "Step08Password!2026", "full_name": "Asset Lead"})
            hdr = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
            ws_id = (await client.get("/api/v1/workspaces/", headers=hdr)).json()["data"][0]["id"]
            proj_id = (await client.post("/api/v1/projects/", headers=hdr, json={"workspace_id": ws_id, "title": "Asset Project"})).json()["data"]["id"]

            # 1. Favorites persistence via /library/favorites/toggle -> /library/state
            fav = await client.post("/api/v1/library/favorites/toggle", headers=hdr, json={"workspace_id": ws_id, "item": {"id": "stk_cobalt_mesh", "title": "Electric Cobalt Mesh Backdrop", "kind": "stock"}})
            assert fav.status_code == 200
            st = await client.get(f"/api/v1/library/state?workspace_id={ws_id}", headers=hdr)
            assert st.status_code == 200
            assert any(f.get("itemId") == "stk_cobalt_mesh" for f in st.json()["data"].get("favorites", []))

            # 2. Import stock PNG & verify license manifest
            imp = await client.post("/api/v1/stock/stk_cobalt_mesh/import", headers=hdr, json={"workspace_id": ws_id, "project_id": proj_id})
            assert imp.status_code == 201
            asset_id = imp.json()["data"]["id"]

            man = await client.get(f"/api/v1/library/license-manifest?workspace_id={ws_id}", headers=hdr)
            assert man.status_code == 200 and man.json()["data"]["summary"]["builtin_stock_count"] == 19

            # 3. Reference-safe delete: insert into scene -> 409 blocked -> force=true succeeds
            sc = await client.post("/api/v1/scenes/", headers=hdr, json={"workspace_id": ws_id, "project_id": proj_id, "title": "Ref Scene"})
            assert sc.status_code == 201
            scene_id = sc.json()["data"]["id"]
            ins = await client.post(f"/api/v1/images/{asset_id}/insert-to-scene/{scene_id}", headers=hdr)
            assert ins.status_code == 200

            d_blocked = await client.delete(f"/api/v1/media/{asset_id}", headers=hdr)
            assert d_blocked.status_code == 409

            d_forced = await client.delete(f"/api/v1/media/{asset_id}?force=true", headers=hdr)
            assert d_forced.status_code == 200
        await eng.dispose()

    asyncio.run(_run())
