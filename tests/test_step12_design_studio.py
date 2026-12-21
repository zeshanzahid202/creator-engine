"""
Step 12 Verification — Professional Design Studio & Responsive Creative Canvas
Tests independent creation, SVG & raster asset import, 10+ layer editing,
multi-page persistence, revision restore/undo, 4-aspect-ratio reflow, and
binary-validated SVG/PNG/JPEG/PDF/ZIP exports.
"""

import asyncio
import copy
import io
import json
import os
import uuid
import zipfile

import cv2
import httpx
import numpy as np
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app


@pytest.fixture
def isolated_env(tmp_path, monkeypatch):
    db_file = tmp_path / "step12_design.db"
    db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    uploads_dir = tmp_path / "uploads"
    exports_dir = tmp_path / "exports"
    uploads_dir.mkdir(parents=True, exist_ok=True)
    exports_dir.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(settings, "DATABASE_URL", db_url)
    monkeypatch.setattr(settings, "STORAGE_UPLOADS", str(uploads_dir))
    monkeypatch.setattr(settings, "STORAGE_EXPORTS", str(exports_dir))
    monkeypatch.setattr(settings, "SECRET_KEY", "step12-design-studio-test-secret-key-0001")

    engine = create_async_engine(db_url, echo=False)
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    monkeypatch.setattr(db_mod, "engine", engine)
    monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)

    return {"engine": engine, "tmp_path": tmp_path}


async def _register_and_auth(client: httpx.AsyncClient, email: str):
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "StrongPassword123!", "full_name": "Step 12 Designer"},
    )
    assert reg.status_code in (200, 201), reg.text
    token = reg.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    ws_res = await client.get("/api/v1/workspaces/", headers=headers)
    assert ws_res.status_code == 200, ws_res.text
    ws_id = ws_res.json()["data"][0]["id"]
    return headers, ws_id


def test_step12_design_studio_end_to_end(isolated_env):
    asyncio.run(_run_step12_end_to_end(isolated_env))


async def _run_step12_end_to_end(isolated_env):
    async with isolated_env["engine"].begin() as conn:
        await conn.run_sync(db_mod.Base.metadata.create_all)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        headers, ws_id = await _register_and_auth(client, f"step12_{uuid.uuid4().hex[:6]}@example.com")

        # 1. Independent scene creation (no other studio required)
        create_res = await client.post(
            "/api/v1/scenes/",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "title": "Step 12 Independent Design",
                "template_id": "tpl_product_launch",
            },
        )
        assert create_res.status_code == 201, create_res.text
        scene_doc = create_res.json()["data"]
        scene_id = scene_doc["id"]
        scene = copy.deepcopy(scene_doc["scene"])

        # 2. Import real SVG into editable layers
        svg_markup = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400">'
            '<circle cx="200" cy="200" r="140" fill="#7650D7"/>'
            '<rect x="110" y="160" width="180" height="80" rx="16" fill="#49D5DF"/>'
            "</svg>"
        )
        svg_res = await client.post(
            "/api/v1/scenes/import-svg",
            headers=headers,
            json={"workspace_id": ws_id, "svg_markup": svg_markup, "title": "Imported Badge"},
        )
        assert svg_res.status_code == 201, svg_res.text
        svg_layers = svg_res.json()["data"]["scene"]["layers"]
        assert len(svg_layers) >= 2

        # 3. Upload a real raster PNG and add image + 10+ diverse layers
        img = np.zeros((160, 240, 3), dtype=np.uint8)
        img[:, :] = (215, 80, 118)
        ok, png_buf = cv2.imencode(".png", img)
        assert ok
        upload_res = await client.post(
            "/api/v1/media/assets/upload",
            headers=headers,
            data={"workspace_id": ws_id},
            files={"file": ("step12_hero.png", png_buf.tobytes(), "image/png")},
        )
        assert upload_res.status_code in (200, 201), upload_res.text
        asset_id = upload_res.json()["data"]["id"]

        base_z = max((l["geometry"]["zIndex"] for l in scene["layers"]), default=0) + 1
        for idx, sl in enumerate(svg_layers):
            sl_copy = copy.deepcopy(sl)
            sl_copy["id"] = f"lyr_svg_{idx}"
            sl_copy["geometry"]["zIndex"] = base_z + idx
            scene["layers"].append(sl_copy)

        extra_specs = [
            ("image", "hero_media", {"assetId": f"asset://{asset_id}", "fit": "cover"}),
            ("text", "headline", {"text": "مرحبا بالعالم"}),
            ("rect", "decorative", {}),
            ("ellipse", "decorative", {}),
            ("path", "decorative", {"shapeKind": "star", "pathData": "M 50 0 L 62 35 L 98 35 L 69 57 L 80 91 L 50 70 L 20 91 L 31 57 L 2 35 L 38 35 Z"}),
            ("rect", "surface", {"qrPayload": "https://unierax.local/step12"}),
            ("rect", "surface", {"chartSpec": {"kind": "bar", "labels": ["Q1", "Q2"], "values": [40, 85]}}),
            ("rect", "surface", {"tableData": {"headers": ["Plan", "Price"], "rows": [["Free", "$0"]]}}),
            ("text", "subtext", {"text": "Verified Step 12 Canvas"}),
            ("rect", "cta_container", {}),
        ]
        for offset, (ltype, role, content) in enumerate(extra_specs):
            z = base_z + len(svg_layers) + offset
            layer = {
                "id": f"lyr_s12_{offset}",
                "type": ltype,
                "role": role,
                "priority": 3,
                "visible": True,
                "locked": False,
                "geometry": {
                    "x": 60 + offset * 25,
                    "y": 80 + offset * 20,
                    "width": 220,
                    "height": 90 if ltype == "text" else 140,
                    "rotation": 0,
                    "opacity": 0.95,
                    "zIndex": z,
                },
                "constraints": {
                    "pinX": "left",
                    "pinY": "top",
                    "marginPx": {"top": 16, "right": 16, "bottom": 16, "left": 16},
                    "preserveAspect": True,
                    "lockBrandToken": False,
                },
                "style": {
                    "fill": "#7650D7" if ltype != "text" else "#F0F0F6",
                    "fontSize": 28 if ltype == "text" else None,
                    "textDirection": "rtl" if (ltype == "text" and role == "headline") else "ltr",
                },
                "content": content,
            }
            scene["layers"].append(layer)

        assert len(scene["layers"]) >= 12

        # Save v2 with 12+ layers
        put_v2 = await client.put(
            f"/api/v1/scenes/{scene_id}",
            headers=headers,
            json={"scene": scene, "change_summary": "Added 10+ layers, SVG import & image asset"},
        )
        assert put_v2.status_code == 200, put_v2.text
        assert put_v2.json()["data"]["current_version_no"] == 2

        # 4. Multi-page add & reload verification
        add_pg = await client.post(
            f"/api/v1/scenes/{scene_id}/ops",
            headers=headers,
            json={"op": "add_page", "page_name": "Artboard 2"},
        )
        assert add_pg.status_code == 200, add_pg.text
        pages = add_pg.json()["data"]["scene"]["scene"].get("pages", [])
        assert len(pages) >= 2

        # Reload from DB via GET
        reloaded = await client.get(f"/api/v1/scenes/{scene_id}", headers=headers)
        assert reloaded.status_code == 200, reloaded.text
        assert len(reloaded.json()["data"]["scene"].get("pages", [])) >= 2
        assert len(reloaded.json()["data"]["scene"]["layers"]) >= 12

        # 5. Revision undo / restore check (restore back to v2 and verify)
        restore_res = await client.post(f"/api/v1/scenes/{scene_id}/restore/2", headers=headers)
        assert restore_res.status_code == 200, restore_res.text
        assert len(restore_res.json()["data"]["scene"]["layers"]) >= 12

        # 6. Reflow across 4 aspect ratios (1:1, 4:5, 9:16, 16:9)
        expected_ratios = {
            "1:1": (1080, 1080),
            "4:5": (1080, 1350),
            "9:16": (1080, 1920),
            "16:9": (1920, 1080),
        }
        for ratio, (exp_w, exp_h) in expected_ratios.items():
            ref_res = await client.post(
                f"/api/v1/scenes/{scene_id}/reflow",
                headers=headers,
                json={"target_aspect": ratio, "persist": True},
            )
            assert ref_res.status_code == 200, ref_res.text
            canvas = ref_res.json()["data"]["scene"]["canvas"]
            assert canvas["aspectRatio"] == ratio
            assert canvas["width"] == exp_w
            assert canvas["height"] == exp_h

        # 7. Export SVG, PNG, JPEG, PDF, and Full ZIP and programmatically validate bytes
        exp_res = await client.post(
            f"/api/v1/scenes/{scene_id}/export",
            headers=headers,
            json={"formats": ["png", "jpeg", "svg", "pdf"], "include_zip": True},
        )
        assert exp_res.status_code == 200, exp_res.text
        artifacts = {a["format"]: a for a in exp_res.json()["data"]["artifacts"]}
        assert set(["png", "jpeg", "svg", "pdf", "zip"]).issubset(artifacts.keys())

        # PNG check
        png_dl = await client.get(artifacts["png"]["download_url"], headers=headers)
        assert png_dl.status_code == 200
        assert png_dl.content[:8] == b"\x89PNG\r\n\x1a\n"
        decoded_png = cv2.imdecode(np.frombuffer(png_dl.content, np.uint8), cv2.IMREAD_COLOR)
        assert decoded_png is not None and decoded_png.shape[1] == 1920 and decoded_png.shape[0] == 1080

        # JPEG check
        jpg_dl = await client.get(artifacts["jpeg"]["download_url"], headers=headers)
        assert jpg_dl.status_code == 200
        assert jpg_dl.content[:3] == b"\xff\xd8\xff"
        decoded_jpg = cv2.imdecode(np.frombuffer(jpg_dl.content, np.uint8), cv2.IMREAD_COLOR)
        assert decoded_jpg is not None and decoded_jpg.shape[1] == 1920 and decoded_jpg.shape[0] == 1080

        # SVG check
        svg_dl = await client.get(artifacts["svg"]["download_url"], headers=headers)
        assert svg_dl.status_code == 200
        svg_text = svg_dl.text
        assert "<svg" in svg_text and "</svg>" in svg_text
        assert "Verified Step 12 Canvas" in svg_text

        # PDF check
        pdf_dl = await client.get(artifacts["pdf"]["download_url"], headers=headers)
        assert pdf_dl.status_code == 200
        assert pdf_dl.content.startswith(b"%PDF-1.4")
        assert b"%%EOF" in pdf_dl.content[-64:]

        # ZIP check
        zip_dl = await client.get(artifacts["zip"]["download_url"], headers=headers)
        assert zip_dl.status_code == 200
        assert zip_dl.content[:4] == b"PK\x03\x04"
        with zipfile.ZipFile(io.BytesIO(zip_dl.content), "r") as zf:
            names = set(zf.namelist())
            assert "manifest.json" in names
            assert any(n.endswith(".png") for n in names)
            assert any(n.endswith(".jpg") or n.endswith(".jpeg") for n in names)
            assert any(n.endswith(".svg") for n in names)
            assert any(n.endswith(".pdf") for n in names)
            manifest = json.loads(zf.read("manifest.json"))
            assert manifest["sceneId"] == scene_id
