"""
Creator Engine — Verification Suite for Clean-Room Stock Media Library,
Expanded SceneGraph v1.0 Templates, Image Studio LUT/Effect Presets & API Routes.
"""

from __future__ import annotations

import asyncio
import os
import uuid
import wave
from pathlib import Path

import cv2
import httpx
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.enhancement.image_studio import process_image_pipeline
from engines.media.stock_library import STOCK_CATALOG, list_stock_items, materialize_stock_asset
from engines.quality.brand_dna import validate_brand_dna
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import get_scene_templates


def _cobalt_brand():
    return validate_brand_dna({
        "schemaVersion": "1.0.0",
        "brandVersionId": "bv_cobalt_rc3",
        "brandName": "Electric Cobalt Lab",
        "deterministicRules": {
            "enforcementMode": "deterministic",
            "palette": {
                "primary": "#0057FF",
                "secondary": "#151D2B",
                "accent": "#00C8E8",
                "background": "#0B1220",
                "surface": "#151D2B",
                "text_primary": "#F7F9FC",
                "text_inverse": "#0B1220",
            },
            "typography": {
                "heading": {"family": "system-ui", "weights": [600, 700], "minSizePx": 24, "tracking": -0.01},
                "body": {"family": "system-ui", "weights": [400, 500], "minSizePx": 14, "tracking": 0.0},
                "caption": {"family": "monospace", "weights": [500], "minSizePx": 12, "tracking": 0.02},
            },
            "logoGovernance": {
                "logoAssetId": "asset://cobalt_mark",
                "minWidthPx": 96,
                "clearSpaceRatio": 0.25,
                "allowedCorners": ["top-left", "top-right"],
            },
            "lexicalRules": {
                "maxHeadlineWords": 14,
                "restrictedWords": ["guaranteed"],
                "requiredDisclaimers": [],
            },
            "minContrastBody": 4.5,
            "minContrastLarge": 3.0,
            "enforcedSafeZones": ["square_clean", "ig_story", "tiktok_reels", "landscape_web"],
        },
        "advisoryGuidance": {
            "enforcementMode": "advisory_non_deterministic",
            "voiceTone": "authoritative",
            "ctaStyle": "direct_action",
            "creativeDirectionNotes": [],
            "allowOptionalAiCopyRewrite": False,
        },
    })


def test_stock_catalog_materialization(tmp_path):
    all_items = list_stock_items()
    assert len(all_items) == len(STOCK_CATALOG) == 19
    assert len(list_stock_items(kind="image")) == 6
    assert len(list_stock_items(kind="svg")) == 8
    assert len(list_stock_items(kind="audio")) == 5
    assert len(list_stock_items(query="cobalt")) >= 2
    assert all(item.get("license") == "Original Clean-Room CC0 (UniEraX)" for item in all_items)

    # Materialize image, svg, and audio stems deterministically
    png_path = materialize_stock_asset("stk_cobalt_mesh", tmp_path)
    assert png_path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")

    svg_path = materialize_stock_asset("stk_badge_verified", tmp_path)
    assert b"<svg" in svg_path.read_bytes()

    wav_path = materialize_stock_asset("stk_audio_ambient", tmp_path)
    with wave.open(str(wav_path), "rb") as wf:
        assert wf.getnchannels() == 2
        assert wf.getframerate() == 44100
        assert wf.getnframes() > 44100


def test_expanded_scene_templates_pass_quality_gate():
    templates = get_scene_templates()
    ids = {t["templateId"] for t in templates}
    assert {
        "tpl_product_launch",
        "tpl_social_promo",
        "tpl_story_spotlight",
        "tpl_saas_feature",
        "tpl_youtube_thumb",
        "tpl_editorial_quote",
        "tpl_webinar_invite",
    }.issubset(ids)

    brand = _cobalt_brand()
    for tpl in templates:
        qg = evaluate_scene_quality(tpl["scene"], brand_dna_input=brand)
        assert qg["blocking_count"] == 0, f"{tpl['templateId']} had blocking QualityGate violations: {qg}"
        assert qg["score"] >= 90


def test_image_studio_new_filter_presets(tmp_path):
    src = tmp_path / "src_img.png"
    out_arr = np.zeros((160, 240, 3), dtype=np.uint8)
    cv2.rectangle(out_arr, (20, 20), (220, 140), (180, 120, 60), -1)
    cv2.circle(out_arr, (120, 80), 40, (240, 240, 240), -1)
    cv2.imwrite(str(src), out_arr)

    for preset in ("duotone_cobalt", "cinema_lut", "clarity_punch", "film_grain"):
        dest = tmp_path / f"out_{preset}.png"
        meta = process_image_pipeline(
            str(src),
            str(dest),
            {"filter_preset": preset, "format": "png", "quality": 95},
        )
        assert dest.is_file() and meta["width"] == 240 and meta["height"] == 160


def test_stock_api_list_preview_and_workspace_import(tmp_path, monkeypatch):
    db_file = tmp_path / "stock_api.db"
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)
    secret = "stock-api-test-cryptographic-secret-key-at-least-64-chars-long!!"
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
            cat = await client.get("/api/v1/stock?kind=all")
            assert cat.status_code == 200 and len(cat.json()["data"]) == 19

            prev = await client.get("/api/v1/stock/stk_cobalt_mesh/preview")
            assert prev.status_code == 200 and prev.content.startswith(b"\x89PNG\r\n\x1a\n")

            reg = await client.post(
                "/api/v1/auth/register",
                json={"email": f"stock_{uuid.uuid4().hex[:6]}@example.com", "password": "StockTestPassword!2026", "full_name": "Stock Tester"},
            )
            assert reg.status_code == 200
            hdr = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
            ws_id = (await client.get("/api/v1/workspaces/", headers=hdr)).json()["data"][0]["id"]

            imp_img = await client.post(
                "/api/v1/stock/stk_cobalt_mesh/import",
                headers=hdr,
                json={"workspace_id": ws_id},
            )
            assert imp_img.status_code == 201 and imp_img.json()["data"]["file_name"] == "stock_cobalt_mesh.png"

            imp_wav = await client.post(
                "/api/v1/stock/stk_audio_ambient/import",
                headers=hdr,
                json={"workspace_id": ws_id},
            )
            assert imp_wav.status_code == 201 and imp_wav.json()["data"]["mime_type"] == "audio/wav"

            media_list = await client.get(f"/api/v1/media/?workspace_id={ws_id}", headers=hdr)
            assert media_list.status_code == 200 and len(media_list.json()["data"]) == 2
        await eng.dispose()

    asyncio.run(_run())
