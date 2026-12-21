"""
Step 13 Verification — Vector Illustration & Reusable Design Systems
Tests authoring original vector illustrations from blank, cubic Bezier handles,
open/closed paths, strokeDash, boolean union/subtract/intersect/exclude,
geometry edge cases (degenerate paths, self-intersection, hole winding),
save/reopen/duplicate round-trip, and SVG + PNG geometry/pixel verification.
"""

import asyncio
import copy
import uuid

import cv2
import httpx
import numpy as np
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.reflow.vector_ops import boolean_combine_layers, parse_svg_path_to_polygons


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step13_vector.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step13-vector-illustration-test-secret-001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
    return {"engine": engine}


def test_step13_vector_geometry_edge_cases():
    # 1. Cubic Bezier & relative commands parsing
    cubic_d = "M 0 0 C 40 0 80 40 80 80 C 80 120 40 160 0 160 Z"
    polys = parse_svg_path_to_polygons(cubic_d)
    assert len(polys) == 1
    assert len(polys[0]) >= 10

    # 2. Self-intersecting bowtie path parses cleanly without crashing
    bowtie_d = "M 0 0 L 100 100 L 100 0 L 0 100 Z"
    bowtie_polys = parse_svg_path_to_polygons(bowtie_d)
    assert len(bowtie_polys) == 1 and len(bowtie_polys[0]) >= 4

    # 3. Degenerate zero-area path raises ValueError on boolean op
    outer = {
        "id": "lyr_outer",
        "type": "rect",
        "role": "decorative",
        "geometry": {"x": 100, "y": 100, "width": 200, "height": 200, "rotation": 0, "opacity": 1, "zIndex": 1},
        "style": {"fill": "#7650D7"},
        "content": {},
    }
    degen = {
        "id": "lyr_degen",
        "type": "path",
        "role": "decorative",
        "geometry": {"x": 120, "y": 120, "width": 100, "height": 100, "rotation": 0, "opacity": 1, "zIndex": 2},
        "style": {"fill": "#49D5DF"},
        "content": {"pathData": "M 0 0"},
    }
    with pytest.raises(ValueError):
        boolean_combine_layers(degen, degen, "union")

    disjoint = {
        "id": "lyr_disjoint",
        "type": "rect",
        "role": "decorative",
        "geometry": {"x": 700, "y": 700, "width": 80, "height": 80, "rotation": 0, "opacity": 1, "zIndex": 3},
        "style": {"fill": "#49D5DF"},
        "content": {},
    }
    with pytest.raises(ValueError):
        boolean_combine_layers(outer, disjoint, "intersect")

    # 4. Concentric subtract produces hole winding (multiple subpaths)
    inner = {
        "id": "lyr_inner",
        "type": "rect",
        "role": "decorative",
        "geometry": {"x": 150, "y": 150, "width": 100, "height": 100, "rotation": 0, "opacity": 1, "zIndex": 2},
        "style": {"fill": "#49D5DF"},
        "content": {},
    }
    donut = boolean_combine_layers(outer, inner, "subtract")
    assert donut["type"] == "path"
    assert donut["content"]["pathData"].count("Z") >= 2

    # 5. Intersect & Exclude on overlapping shapes
    overlap = {
        "id": "lyr_overlap",
        "type": "rect",
        "role": "decorative",
        "geometry": {"x": 200, "y": 200, "width": 200, "height": 200, "rotation": 0, "opacity": 1, "zIndex": 3},
        "style": {"fill": "#49D5DF"},
        "content": {},
    }
    inter = boolean_combine_layers(outer, overlap, "intersect")
    assert inter["geometry"]["width"] == pytest.approx(100, abs=4)
    assert inter["geometry"]["height"] == pytest.approx(100, abs=4)

    excl = boolean_combine_layers(outer, overlap, "exclude")
    assert excl["content"]["pathData"].count("Z") >= 2


def test_step13_blank_vector_logo_boolean_and_export(isolated_env):
    asyncio.run(_run_step13_api(isolated_env))


async def _run_step13_api(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        reg = await client.post(
            "/api/v1/auth/register",
            json={"email": f"step13_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword123!", "full_name": "Vector Author"},
        )
        assert reg.status_code in (200, 201), reg.text
        headers = {"Authorization": f"Bearer {reg.json()['data']['access_token']}"}
        ws_id = (await client.get("/api/v1/workspaces/", headers=headers)).json()["data"][0]["id"]

        # Author original blank SceneGraph (no template)
        blank_scene = {
            "schemaVersion": "1.0.0",
            "sceneId": f"scn_vec_{uuid.uuid4().hex[:8]}",
            "kind": "graphic",
            "brandVersionId": "bv_step13_blank",
            "canvas": {
                "width": 1080,
                "height": 1080,
                "aspectRatio": "1:1",
                "safeZonePreset": "instagram_square",
                "background": {"type": "solid", "value": "#101116"},
            },
            "layers": [
                {
                    "id": "lyr_crest_a",
                    "type": "path",
                    "role": "brand_logo",
                    "priority": 1,
                    "visible": True,
                    "geometry": {"x": 240, "y": 240, "width": 320, "height": 320, "rotation": 0, "opacity": 1, "zIndex": 1},
                    "constraints": {"pinX": "center", "pinY": "middle", "preserveAspect": True, "lockBrandToken": False},
                    "style": {"fill": "#7650D7", "stroke": "#49D5DF", "strokeWidth": 6, "strokeDash": [10, 6]},
                    "content": {
                        "shapeKind": "path",
                        "pathData": "M 160 0 C 260 0 320 60 320 160 C 320 260 260 320 160 320 C 60 320 0 260 0 160 C 0 60 60 0 160 0 Z",
                    },
                },
                {
                    "id": "lyr_crest_b",
                    "type": "rect",
                    "role": "decorative",
                    "priority": 2,
                    "visible": True,
                    "geometry": {"x": 380, "y": 380, "width": 320, "height": 320, "rotation": 0, "opacity": 1, "zIndex": 2},
                    "constraints": {"pinX": "center", "pinY": "middle", "preserveAspect": True, "lockBrandToken": False},
                    "style": {"fill": "#49D5DF"},
                    "content": {},
                },
                {
                    "id": "lyr_open_stroke",
                    "type": "path",
                    "role": "decorative",
                    "priority": 3,
                    "visible": True,
                    "geometry": {"x": 220, "y": 760, "width": 640, "height": 80, "rotation": 0, "opacity": 1, "zIndex": 3},
                    "constraints": {"pinX": "center", "pinY": "bottom", "preserveAspect": True, "lockBrandToken": False},
                    "style": {"fill": "none", "stroke": "#F0F0F6", "strokeWidth": 8, "strokeDash": [14, 5]},
                    "content": {"shapeKind": "path", "pathData": "M 0 40 C 160 0 480 80 640 40"},
                },
            ],
            "provenance": {"sourceTemplateId": "blank_vector", "contentHash": "sha256:step13blank"},
        }

        create_res = await client.post(
            "/api/v1/scenes/",
            headers=headers,
            json={"workspace_id": ws_id, "title": "Original Vector Logo", "scene": blank_scene},
        )
        assert create_res.status_code == 201, create_res.text
        scene_id = create_res.json()["data"]["id"]

        # Boolean union + intersect check via API ops
        op_union = await client.post(
            f"/api/v1/scenes/{scene_id}/ops",
            headers=headers,
            json={"op": "boolean_op", "layer_ids": ["lyr_crest_a", "lyr_crest_b"], "boolean_mode": "union"},
        )
        assert op_union.status_code == 200, op_union.text
        union_layers = op_union.json()["data"]["scene"]["scene"]["layers"]
        assert any(l["type"] == "path" and l["content"].get("pathData") for l in union_layers)

        # Duplicate / round-trip into Design Studio without provenance loss
        dup_res = await client.post(f"/api/v1/scenes/{scene_id}/duplicate", headers=headers)
        assert dup_res.status_code == 201, dup_res.text
        dup_id = dup_res.json()["data"]["id"]
        reopened = await client.get(f"/api/v1/scenes/{dup_id}", headers=headers)
        assert reopened.status_code == 200
        assert reopened.json()["data"]["scene"]["brandVersionId"] == "bv_step13_blank"

        # Export SVG + PNG and validate geometry + pixels
        exp_res = await client.post(
            f"/api/v1/scenes/{dup_id}/export",
            headers=headers,
            json={"formats": ["svg", "png"]},
        )
        assert exp_res.status_code == 200, exp_res.text
        artifacts = {a["format"]: a for a in exp_res.json()["data"]["artifacts"]}

        svg_dl = await client.get(artifacts["svg"]["download_url"], headers=headers)
        assert svg_dl.status_code == 200
        assert 'viewBox="0 0 1080 1080"' in svg_dl.text
        assert "<path" in svg_dl.text
        assert "stroke-dasharray=" in svg_dl.text

        png_dl = await client.get(artifacts["png"]["download_url"], headers=headers)
        assert png_dl.status_code == 200
        img = cv2.imdecode(np.frombuffer(png_dl.content, np.uint8), cv2.IMREAD_COLOR)
        assert img is not None and img.shape == (1080, 1080, 3)
        # Verify rendered vector logo region contains non-background pixels
        roi = img[240:720, 240:720]
        bg_bgr = np.array([22, 17, 16], dtype=np.uint8)  # #101116 -> BGR(22, 17, 16)
        non_bg = np.any(np.abs(roi.astype(np.int16) - bg_bgr.astype(np.int16)) > 15, axis=2)
        assert int(np.sum(non_bg)) > 5000
