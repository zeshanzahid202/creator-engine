"""
Sprint 1 Regression Tests — Modules 01, 02, 09, 16, 17
Verifies real scannable QR output, vector path/boolean/tracing/SVG import,
WCAG palette harmony, multi-page PDF & editable PPTX/DOCX exports, and API persistence.
"""

from __future__ import annotations

import asyncio
import io
import uuid
import zipfile

import cv2
import httpx
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.media.stock_library import list_stock_items, materialize_stock_asset
from engines.reflow.reflow_solver import get_scene_templates
from engines.reflow.scene_graph import validate_scene_graph
from engines.reflow.scene_ops import reorder_layer_z
from engines.reflow.vector_ops import (
    boolean_combine_layers,
    build_polygon_path,
    build_star_path,
    generate_wcag_palette,
    import_svg_to_layers,
    trace_raster_to_vector_layers,
)
from engines.rendering.creative_renderer import render_scene_raster, render_scene_to_pdf, render_scene_to_svg
from engines.rendering.office_exporter import export_document_to_docx, export_scene_to_pptx


def _rich_multipage_scene() -> dict:
    return {
        "schemaVersion": "1.0.0",
        "id": "scn_sprint1_full",
        "kind": "graphic",
        "brandVersionId": "bv_default",
        "canvas": {
            "width": 1080,
            "height": 1080,
            "aspectRatio": "1:1",
            "fps": 30,
            "durationMs": 0,
            "background": {"type": "solid", "value": "#101116"},
            "safeZonePreset": "square_clean",
            "gridEnabled": True,
            "gridSize": 48,
        },
        "layers": [
            {
                "id": "lyr_star",
                "type": "path",
                "role": "decorative",
                "priority": 1,
                "geometry": {"x": 80, "y": 80, "width": 240, "height": 240, "rotation": 0, "zIndex": 1},
                "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                "style": {"fill": "#7650D7", "stroke": "#FFFFFF", "strokeWidth": 3, "blendMode": "normal"},
                "content": {"shapeKind": "star", "pathData": build_star_path(240, 240, 5), "textOnPath": "VECTOR"},
            },
            {
                "id": "lyr_hex",
                "type": "path",
                "role": "decorative",
                "priority": 2,
                "geometry": {"x": 180, "y": 140, "width": 240, "height": 240, "rotation": 0, "zIndex": 2},
                "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                "style": {"fill": "#49D5DF"},
                "content": {"shapeKind": "polygon", "pathData": build_polygon_path(240, 240, 6)},
            },
            {
                "id": "lyr_qr",
                "type": "qr",
                "role": "decorative",
                "priority": 3,
                "geometry": {"x": 660, "y": 80, "width": 320, "height": 320, "rotation": 0, "zIndex": 3},
                "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                "style": {"fill": "#000000"},
                "content": {"qrPayload": "https://unierax.example/sprint1"},
            },
            {
                "id": "lyr_chart",
                "type": "chart",
                "role": "decorative",
                "priority": 4,
                "geometry": {"x": 80, "y": 420, "width": 480, "height": 320, "rotation": 0, "zIndex": 4},
                "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                "style": {"fill": "#49D5DF"},
                "content": {"chartSpec": {"kind": "bar", "title": "Output Growth", "labels": ["M1", "M2", "M3"], "values": [24, 52, 91]}},
            },
            {
                "id": "lyr_table",
                "type": "table",
                "role": "decorative",
                "priority": 5,
                "geometry": {"x": 80, "y": 780, "width": 900, "height": 220, "rotation": 0, "zIndex": 5},
                "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                "style": {"fill": "#191B24"},
                "content": {"tableData": {"headers": ["Module", "Format", "Status"], "rows": [["Design", "SVG/PDF", "Verified"], ["Decks", "PPTX", "Verified"]]}},
            },
        ],
        "pages": [
            {
                "id": "page_01",
                "name": "Overview",
                "notes": "Introduce system architecture on slide 1.",
                "layers": [
                    {
                        "id": "p1_txt",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "geometry": {"x": 80, "y": 140, "width": 900, "height": 140, "rotation": 0, "zIndex": 1},
                        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                        "style": {"fill": "#FFFFFF", "fontSize": 56},
                        "content": {"text": "Editable Slide One"},
                    }
                ],
            },
            {
                "id": "page_02",
                "name": "Metrics & Table",
                "notes": "Walk through Q1-Q3 milestones.",
                "layers": [
                    {
                        "id": "p2_tbl",
                        "type": "table",
                        "role": "decorative",
                        "priority": 1,
                        "geometry": {"x": 80, "y": 140, "width": 880, "height": 280, "rotation": 0, "zIndex": 1},
                        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                        "style": {"fill": "#191B24"},
                        "content": {"tableData": {"headers": ["KPI", "Value"], "rows": [["Latency", "< 20ms"], ["Exports", "Verified"]]}},
                    }
                ],
            },
        ],
        "provenance": {"sourceTemplateId": "tpl_test_s1", "contentHash": "1122334455667788"},
    }


def test_sprint1_vector_qr_multipage_pdf_pptx_docx(tmp_path):
    scene = _rich_multipage_scene()
    validate_scene_graph(scene)

    svg_path = tmp_path / "design.svg"
    png_path = tmp_path / "design.png"
    pdf_path = tmp_path / "deck.pdf"
    pptx_path = tmp_path / "deck.pptx"
    docx_path = tmp_path / "brief.docx"

    svg_meta = render_scene_to_svg(scene, str(svg_path))
    png_meta = render_scene_raster(scene, str(png_path), "png")
    pdf_meta = render_scene_to_pdf(scene, str(pdf_path))
    pptx_meta = export_scene_to_pptx(scene, str(pptx_path))
    docx_meta = export_document_to_docx(
        "Executive Brief",
        "# Strategic Overview\n\n- Zero paid external dependencies\n\n| Feature | Status |\n|---|---|\n| PPTX | Editable |\n| DOCX | Editable |",
        str(docx_path),
        subtitle="Release Readiness",
    )

    assert "<textPath" in svg_path.read_text(encoding="utf-8")
    assert svg_meta["file_size_bytes"] > 500
    assert png_meta["width"] == 1080 and png_meta["height"] == 1080

    # Verify QR code genuinely decodes with OpenCV QRCodeDetector
    rendered = cv2.imread(str(png_path))
    qr_roi = rendered[60:420, 640:1000]
    decoded, _, _ = cv2.QRCodeDetector().detectAndDecode(qr_roi)
    assert decoded == "https://unierax.example/sprint1"

    # Multi-page PDF checks
    pdf_bytes = pdf_path.read_bytes()
    assert pdf_bytes.startswith(b"%PDF-1.4")
    assert pdf_meta["page_count"] == 2
    assert b"/Count 2" in pdf_bytes

    # Editable PPTX XML verification
    assert pptx_meta["slide_count"] == 2
    with zipfile.ZipFile(pptx_path, "r") as zf:
        names = set(zf.namelist())
        assert "ppt/slides/slide1.xml" in names
        assert "ppt/slides/slide2.xml" in names
        assert "ppt/notesSlides/notesSlide1.xml" in names
        s1_text = zf.read("ppt/slides/slide1.xml").decode("utf-8")
        assert "Editable Slide One" in s1_text
        s2_text = zf.read("ppt/slides/slide2.xml").decode("utf-8")
        assert "Latency" in s2_text

    # Editable DOCX XML verification
    assert docx_meta["file_size_bytes"] > 800
    with zipfile.ZipFile(docx_path, "r") as zf:
        doc_xml = zf.read("word/document.xml").decode("utf-8")
        assert "Strategic Overview" in doc_xml
        assert "Editable" in doc_xml

    # Boolean vector ops, SVG import, raster tracing & z-order
    bool_res = boolean_combine_layers(scene["layers"][0], scene["layers"][1], "subtract")
    assert bool_res["type"] == "path" and bool_res["content"]["pathData"].startswith("M")
    imported = import_svg_to_layers(svg_path.read_text(encoding="utf-8"))
    assert len(imported) >= 3
    traced, _, _ = trace_raster_to_vector_layers(png_path.read_bytes())
    assert len(traced) >= 1
    z_reordered = reorder_layer_z(scene, "lyr_star", "front")
    assert max(l["geometry"]["zIndex"] for l in z_reordered["layers"]) == next(
        l["geometry"]["zIndex"] for l in z_reordered["layers"] if l["id"] == "lyr_star"
    )
    pal = generate_wcag_palette("#7650D7", "triadic")
    assert len(pal["swatches"]) == 4


def test_sprint1_curated_templates_and_stock_validation(tmp_path):
    templates = get_scene_templates()
    categories = {t.get("category") for t in templates}
    assert len(templates) >= 20
    assert {"Presentations", "Infographics", "Resumes", "Certificates", "Lower Thirds"}.issubset(categories)
    for t in templates:
        validate_scene_graph(t["scene"])

    stock = list_stock_items()
    assert len(stock) >= 18
    for item in stock:
        path = materialize_stock_asset(item["id"], tmp_path)
        assert path.is_file() and path.stat().st_size > 100


def test_sprint1_api_svg_import_trace_ops_pptx_docx(tmp_path, monkeypatch):
    iso_db = (tmp_path / "sprint1_e2e.db").as_posix()
    iso_storage = tmp_path / "storage"
    for sub in ("uploads", "previews", "exports", "temporary"):
        (iso_storage / sub).mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(iso_storage))
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(iso_storage / "uploads"))
    monkeypatch.setattr(settings, "STORAGE_PREVIEWS", str(iso_storage / "previews"))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(iso_storage / "exports"))
    monkeypatch.setattr(settings, "STORAGE_TEMPORARY", str(iso_storage / "temporary"))

    eng = create_async_engine(f"sqlite+aiosqlite:///{iso_db}", future=True)
    sess_maker = async_sessionmaker(bind=eng, class_=AsyncSession, expire_on_commit=False, autoflush=False)
    monkeypatch.setattr(db_mod, "engine", eng)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", sess_maker)

    async def _run():
        await db_mod.init_db()
        try:
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                reg = await client.post(
                    "/api/v1/auth/register",
                    json={"email": f"sprint1_{uuid.uuid4().hex[:6]}@studio.test", "password": "Sprint1TestPassword!2026"},
                )
                assert reg.status_code == 200, reg.text
                headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
                ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

                svg_markup = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400"><rect x="40" y="40" width="220" height="220" fill="#7650D7"/><circle cx="240" cy="240" r="100" fill="#49D5DF"/></svg>'
                imp_res = await client.post(
                    "/api/v1/scenes/import-svg",
                    headers=headers,
                    json={"workspace_id": ws_id, "title": "SVG Test Import", "svg_markup": svg_markup},
                )
                assert imp_res.status_code == 201, imp_res.text
                scene_id = imp_res.json()["data"]["id"]
                layers = imp_res.json()["data"]["scene"]["layers"]
                assert len(layers) == 2

                op_res = await client.post(
                    f"/api/v1/scenes/{scene_id}/ops",
                    headers=headers,
                    json={"op": "boolean_op", "layer_ids": [layers[0]["id"], layers[1]["id"]], "boolean_mode": "union"},
                )
                assert op_res.status_code == 200, op_res.text
                assert any(l["type"] == "path" for l in op_res.json()["data"]["scene"]["scene"]["layers"])

                exp_res = await client.post(
                    f"/api/v1/scenes/{scene_id}/export",
                    headers=headers,
                    json={"formats": ["pptx", "pdf"]},
                )
                assert exp_res.status_code == 200, exp_res.text
                artifacts = {a["format"]: a for a in exp_res.json()["data"]["artifacts"]}
                assert "pptx" in artifacts and "pdf" in artifacts
                dl_pptx = await client.get(artifacts["pptx"]["download_url"], headers=headers)
                assert dl_pptx.status_code == 200
                assert zipfile.ZipFile(io.BytesIO(dl_pptx.content)).testzip() is None

                img = np.zeros((240, 240, 3), dtype=np.uint8)
                cv2.circle(img, (120, 120), 60, (255, 180, 40), -1)
                _, buf = cv2.imencode(".png", img)
                tr_res = await client.post(
                    "/api/v1/scenes/trace-image",
                    headers=headers,
                    data={"workspace_id": ws_id, "title": "Traced Circle"},
                    files={"file": ("circle.png", buf.tobytes(), "image/png")},
                )
                assert tr_res.status_code == 201, tr_res.text
                assert any(l["type"] == "path" for l in tr_res.json()["data"]["scene"]["layers"])

                pal_res = await client.get("/api/v1/scenes/palette-harmony?base_hex=%231D4ED8&scheme=complementary", headers=headers)
                assert pal_res.status_code == 200
                assert len(pal_res.json()["data"]["swatches"]) == 4

                dx_res = await client.post(
                    "/api/v1/writing/export-docx",
                    headers=headers,
                    json={"workspace_id": ws_id, "title": "Launch Plan", "markdown_body": "# Goal\n\nShip v1 cleanly."},
                )
                assert dx_res.status_code == 200
                with zipfile.ZipFile(io.BytesIO(dx_res.content)) as zf:
                    assert "Goal" in zf.read("word/document.xml").decode("utf-8")
        finally:
            await eng.dispose()

    asyncio.run(_run())
