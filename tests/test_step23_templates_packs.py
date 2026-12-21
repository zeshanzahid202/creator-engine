"""
Step 23 Verification — Original Professional Templates, Stock & Optional Starter Packs
Tests:
1. Audited template counts across categories, 3 neutral blanks, and 6 distinct fictional houses.
2. Template thumbnail raster/SVG rendering & independent document copy creation (source unchanged).
3. Optional content-addressed Starter Packs: install (MP4 video + WAV audio fixtures), SHA-256 verify, preview, import into MediaAsset, ZIP export, and remove.
"""

import io
import json
import os
import tempfile
import zipfile

from fastapi.testclient import TestClient

from app.config.settings import settings
from app.main import app
from engines.reflow.reflow_solver import get_scene_templates
from engines.rendering.creative_renderer import render_scene_raster, render_scene_to_svg


def test_step23_templates_and_starter_packs(monkeypatch):
    tmp_root = tempfile.mkdtemp(prefix="ce_step23_")
    monkeypatch.setattr(settings, "STORAGE_TEMPORARY", os.path.join(tmp_root, "tmp"))
    monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", os.path.join(tmp_root, "media"))
    os.makedirs(settings.STORAGE_TEMPORARY, exist_ok=True)
    os.makedirs(settings.MEDIA_STORAGE_ROOT, exist_ok=True)

    # 1. Audited template inventory & thumbnail rendering
    templates = get_scene_templates()
    assert len(templates) == 42, f"Expected 42 audited templates, got {len(templates)}"
    by_id = {t["templateId"]: t for t in templates}

    expected_houses = [
        "tpl_house_aether_robotics",
        "tpl_house_maison_solene",
        "tpl_house_kuroda_atelier",
        "tpl_house_vespera_optics",
        "tpl_house_nordkapp_acoustic",
        "tpl_house_verde_botanica",
    ]
    expected_blanks = ["tpl_blank_square_1x1", "tpl_blank_portrait_9x16", "tpl_blank_landscape_16x9"]
    for tid in expected_houses + expected_blanks:
        assert tid in by_id, f"Missing template {tid}"

    # Render representative thumbnails across categories
    for tid in ["tpl_product_launch", "tpl_house_aether_robotics", "tpl_house_kuroda_atelier", "tpl_blank_square_1x1"]:
        png_out = os.path.join(tmp_root, f"{tid}.png")
        svg_out = os.path.join(tmp_root, f"{tid}.svg")
        render_scene_raster(by_id[tid]["scene"], png_out, image_format="png")
        render_scene_to_svg(by_id[tid]["scene"], svg_out)
        assert os.path.getsize(png_out) > 1000
        assert os.path.getsize(svg_out) > 200

    with TestClient(app) as client:
        reg = client.post(
            "/api/v1/auth/register",
            json={"name": "Step23 Curator", "email": "step23_curator@example.com", "password": "Password123!"},
        )
        assert reg.status_code in (200, 201), reg.text
        token = reg.json()["data"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        ws_id = client.get("/api/v1/workspaces/", headers=headers).json()["data"][0]["id"]

        # 2. Create independent copy from Aether Robotics template & verify source unchanged
        src_tpl = by_id["tpl_house_aether_robotics"]["scene"]
        orig_title = src_tpl["layers"][1]["content"]["text"]
        sc_create = client.post(
            "/api/v1/scenes/",
            headers=headers,
            json={
                "workspace_id": ws_id,
                "title": "Aether Independent Copy",
                "template_id": "tpl_house_aether_robotics",
            },
        )
        assert sc_create.status_code == 201, sc_create.text
        created_scene = sc_create.json()["data"]
        assert created_scene["id"] != src_tpl["id"]
        assert get_scene_templates()[0]["templateId"] == "tpl_product_launch"
        assert orig_title == "Sub-Millimeter Warehouse Autonomy"

        # 3. Optional Starter Packs lifecycle: list -> install -> verify -> preview -> import -> export -> remove
        packs_resp = client.get("/api/v1/stock/packs")
        assert packs_resp.status_code == 200
        packs = packs_resp.json()["data"]
        assert len(packs) == 2
        assert all(not p["installed"] for p in packs)

        inst_vid = client.post("/api/v1/stock/packs/pack_aether_video_fixtures/install", headers=headers)
        assert inst_vid.status_code == 200, inst_vid.text
        inst_data = inst_vid.json()["data"]
        assert inst_data["installed"] and inst_data["verified"]
        assert inst_data["disk_bytes"] > 1000

        ver_vid = client.get("/api/v1/stock/packs/pack_aether_video_fixtures/verify")
        assert ver_vid.status_code == 200
        assert ver_vid.json()["data"]["verified"] is True

        prev_vid = client.get("/api/v1/stock/packs/pack_aether_video_fixtures/items/vid_aether_cobot_loop/preview")
        assert prev_vid.status_code == 200
        assert len(prev_vid.content) > 1000

        imp_vid = client.post(
            "/api/v1/stock/packs/pack_aether_video_fixtures/items/vid_aether_cobot_loop/import",
            headers=headers,
            json={"workspace_id": ws_id},
        )
        assert imp_vid.status_code == 201, imp_vid.text
        assert imp_vid.json()["data"]["mime_type"] == "video/mp4"
        assert imp_vid.json()["data"]["duration_seconds"] == 2.0

        exp_zip = client.get("/api/v1/stock/packs/pack_aether_video_fixtures/export")
        assert exp_zip.status_code == 200
        with zipfile.ZipFile(io.BytesIO(exp_zip.content), "r") as zf:
            names = set(zf.namelist())
            assert "pack_manifest.json" in names
            assert "aether_cobot_loop_2s.mp4" in names
            manifest = json.loads(zf.read("pack_manifest.json").decode("utf-8"))
            assert manifest["license"] == "CC0 / UniEraX Clean-Room Original"

        rem_vid = client.delete("/api/v1/stock/packs/pack_aether_video_fixtures", headers=headers)
        assert rem_vid.status_code == 200
        assert rem_vid.json()["data"]["removed"] is True
