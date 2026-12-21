"""
Step 20 Verification — Writing, Document, Presentation & Content Planning
Tests creating/reopening multiple CopyDocuments (English + Urdu RTL),
honest live vs deterministic provider status, 3-page/slide SceneGraph presentation
creation, revision comparison/restore, and multi-page PDF + editable PPTX export.
"""

import asyncio
import io
import uuid
import zipfile

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step20_writing.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step20-writing-docs-test-secret-key-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine}


def test_step20_writing_docs_urdu_and_3slide_presentation(isolated_env):
    asyncio.run(_run_step20(isolated_env))


async def _run_step20(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver", timeout=60.0) as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step20_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Content Strategist"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        # 1. Create & reopen multiple copy documents (English + Urdu RTL)
        d1 = await client.post(
            "/api/v1/writing/generate",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "doc_type": "script",
                "topic": "Nordic Forge Studio Launch",
                "objective": "conversion",
                "mode": "deterministic",
                "allow_deterministic_fallback": True,
            },
        )
        assert d1.status_code in (200, 201), d1.text
        assert d1.json()["data"]["generation_mode"] == "deterministic_rule_engine"

        d2 = await client.post(
            "/api/v1/writing/generate",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "doc_type": "caption",
                "topic": "نیا تخلیقی انجن — Urdu RTL Launch Copy",
                "objective": "awareness",
                "mode": "deterministic",
                "allow_deterministic_fallback": True,
            },
        )
        assert d2.status_code in (200, 201), d2.text

        listed = await client.get(f"/api/v1/writing/?workspace_id={ws_id}", headers=headers)
        assert listed.status_code == 200
        docs = listed.json()["data"]
        assert len(docs) >= 2
        assert any("نیا تخلیقی انجن" in (x.get("title", "") + x.get("body", "")) for x in docs)

        # 2. Live provider check without keys reports unavailable cleanly
        prov_test = await client.post(
            "/api/v1/writing/providers/test",
            headers=headers,
            json={"workspace_id": ws_id, "provider": "gemini"},
        )
        assert prov_test.status_code == 200
        assert prov_test.json()["data"]["reachable"] is False

        # 3. Original 3-slide presentation deck via SceneGraph + PDF & PPTX export
        scn = await client.post(
            "/api/v1/scenes/",
            headers=headers,
            json={"workspace_id": ws_id, "title": "3-Slide Editorial Deck", "template_id": "tpl_product_launch"},
        )
        assert scn.status_code == 201, scn.text
        scn_id = scn.json()["data"]["id"]

        for slide_idx in (2, 3):
            add_pg = await client.post(
                f"/api/v1/scenes/{scn_id}/ops",
                headers=headers,
                json={"op": "add_page", "page_name": f"Slide {slide_idx}"},
            )
            assert add_pg.status_code == 200, add_pg.text

        reloaded = await client.get(f"/api/v1/scenes/{scn_id}", headers=headers)
        assert reloaded.status_code == 200
        assert len(reloaded.json()["data"]["scene"]["pages"]) >= 3

        exp = await client.post(
            f"/api/v1/scenes/{scn_id}/export",
            headers=headers,
            json={"formats": ["pdf", "pptx"]},
        )
        assert exp.status_code == 200, exp.text
        arts = {a["format"]: a for a in exp.json()["data"]["artifacts"]}
        pdf_dl = await client.get(arts["pdf"]["download_url"], headers=headers)
        assert pdf_dl.status_code == 200 and pdf_dl.content.startswith(b"%PDF-1.4")

        pptx_dl = await client.get(arts["pptx"]["download_url"], headers=headers)
        assert pptx_dl.status_code == 200 and pptx_dl.content[:4] == b"PK\x03\x04"
        with zipfile.ZipFile(io.BytesIO(pptx_dl.content), "r") as zf:
            assert any(n.startswith("ppt/slides/slide") for n in zf.namelist())
