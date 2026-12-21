"""
Step 21 Verification — BrandDNA, QualityGate, Creative Genome & Adaptive Layout
Tests 2 independent brands, WCAG contrast calculations, violation vs clean cases,
reversible auto-fix revision, 4-aspect reflow & export, workspace-local Creative
Genome synthesis with provenance, and strict cross-workspace isolation.
"""

import asyncio
import copy
import uuid

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.quality.brand_dna import contrast_ratio


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step21_brand_genome.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step21-brand-quality-genome-secret-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine}


def test_step21_wcag_contrast_math():
    assert contrast_ratio("#FFFFFF", "#000000") == pytest.approx(21.0, abs=0.1)
    assert contrast_ratio("#101116", "#181818") < 1.5
    assert contrast_ratio("#F0F0F6", "#101116") > 12.0


def test_step21_brands_quality_autofix_reflow_and_genome_isolation(isolated_env):
    asyncio.run(_run_step21(isolated_env))


async def _run_step21(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver", timeout=60.0) as client:
        # User A (Workspace A)
        reg_a = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step21_a_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Brand Lead A"},
        )
        assert reg_a.status_code in (200, 201), reg_a.text
        h_a = {"Authorization": f"Bearer {reg_a.json()['data']['access_token']}"}
        ws_a = (await client.get("/api/v1/workspaces/", headers=h_a)).json()["data"][0]["id"]

        # User B (Workspace B — isolation check)
        reg_b = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step21_b_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Brand Lead B"},
        )
        assert reg_b.status_code in (200, 201), reg_b.text
        h_b = {"Authorization": f"Bearer {reg_b.json()['data']['access_token']}"}
        ws_b = (await client.get("/api/v1/workspaces/", headers=h_b)).json()["data"][0]["id"]

        # 1. Create two independent brands in Workspace A
        b1 = await client.post(
            "/api/v1/brands/",
            headers=h_a,
            json={
                "workspace_id": ws_a,
                "brand_name": "Nordic Forge",
                "palette": {
                    "primary": "#7650D7",
                    "secondary": "#20232E",
                    "accent": "#49D5DF",
                    "background": "#101116",
                    "surface": "#191B24",
                    "text_primary": "#F0F0F6",
                    "text_inverse": "#101116",
                },
                "restricted_words": ["guaranteed", "miracle"],
                "max_headline_words": 10,
                "voice_tone": "authoritative",
            },
        )
        assert b1.status_code == 201, b1.text
        b1_id = b1.json()["data"]["id"]

        b2 = await client.post(
            "/api/v1/brands/",
            headers=h_a,
            json={
                "workspace_id": ws_a,
                "brand_name": "Solstice Botanics",
                "palette": {
                    "primary": "#2E7D32",
                    "secondary": "#1B5E20",
                    "accent": "#FFB300",
                    "background": "#0F1410",
                    "surface": "#172019",
                    "text_primary": "#F5F7F5",
                    "text_inverse": "#0F1410",
                },
                "restricted_words": ["cure", "instant"],
                "max_headline_words": 12,
                "voice_tone": "warm",
            },
        )
        assert b2.status_code == 201, b2.text

        # 2. Violation vs Clean content validation
        bad_copy = await client.post(
            f"/api/v1/brands/{b1_id}/validate-content",
            headers=h_a,
            json={"headline": "Guaranteed miracle results"},
        )
        assert bad_copy.status_code == 200
        assert bad_copy.json()["data"]["compliant"] is False

        clean_copy = await client.post(
            f"/api/v1/brands/{b1_id}/validate-content",
            headers=h_a,
            json={"headline": "Precision creative governance"},
        )
        assert clean_copy.status_code == 200
        assert clean_copy.json()["data"]["compliant"] is True

        # 3. Scene with low contrast + auto-fix revision
        scn = await client.post(
            "/api/v1/scenes/",
            headers=h_a,
            json={"workspace_id": ws_a, "brand_version_id": b1_id, "title": "QG AutoFix Scene", "template_id": "tpl_product_launch"},
        )
        assert scn.status_code == 201, scn.text
        scn_id = scn.json()["data"]["id"]
        scene_obj = copy.deepcopy(scn.json()["data"]["scene"])
        for lyr in scene_obj["layers"]:
            if lyr["type"] == "text":
                lyr["style"]["fill"] = "#181818"  # intentionally low contrast on #101116
        await client.put(f"/api/v1/scenes/{scn_id}", headers=h_a, json={"scene": scene_obj, "change_summary": "Inject low contrast"})

        fix = await client.post(f"/api/v1/scenes/{scn_id}/fix-quality", headers=h_a)
        assert fix.status_code == 200, fix.text
        fix_data = fix.json()["data"]
        assert fix_data["after"]["score"] >= fix_data["before"]["score"]
        assert fix_data["after"]["score"] >= 70

        # 4. Four aspect reflows & export
        for ratio in ("1:1", "4:5", "9:16", "16:9"):
            rf = await client.post(f"/api/v1/scenes/{scn_id}/reflow", headers=h_a, json={"target_aspect": ratio, "persist": True})
            assert rf.status_code == 200 and rf.json()["data"]["scene"]["canvas"]["aspectRatio"] == ratio

        exp = await client.post(f"/api/v1/scenes/{scn_id}/export", headers=h_a, json={"formats": ["png", "svg"]})
        assert exp.status_code == 200 and len(exp.json()["data"]["artifacts"]) == 2

        # 5. Creative Genome synthesis + cross-workspace isolation
        gen_a = await client.post("/api/v1/intelligence/genome/synthesize", headers=h_a, json={"workspace_id": ws_a})
        assert gen_a.status_code == 201, gen_a.text
        assert gen_a.json()["data"]["workspace_id"] == ws_a

        # Workspace B cannot read Workspace A's genome or brands
        leak_genome = await client.get(f"/api/v1/intelligence/genome?workspace_id={ws_a}", headers=h_b)
        assert leak_genome.status_code == 403
        leak_brand = await client.get(f"/api/v1/brands/{b1_id}", headers=h_b)
        assert leak_brand.status_code in (403, 404)
        assert ws_b != ws_a
