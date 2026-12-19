"""
Creator Engine — Verification Suite for Curated Offline Google Fonts Library,
On-Demand Download & License Preservation, Security Checks, FastAPI Endpoints,
and SceneGraph Typography Extensions.
"""

from __future__ import annotations

import asyncio
import json
import uuid
from pathlib import Path

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config.settings import settings
from app.core import database as db_mod
from app.main import app
from engines.media.font_library import (
    build_compliance_manifest,
    download_font_files,
    is_safe_google_fonts_url,
    list_catalog_fonts,
    load_font_catalog,
    parse_metadata_pb,
    read_font_license,
    remove_cached_font,
    safe_font_path,
    save_preferences,
    load_preferences,
    summarize_installed,
)
from engines.reflow.scene_graph import validate_scene_graph
from engines.rendering.creative_renderer import render_scene_to_svg


def _mock_fetcher(url: str, method: str = "GET"):
    if not is_safe_google_fonts_url(url):
        return 403, b""
    if url.endswith(".txt"):
        return 200, f"PRESERVED OFFICIAL LICENSE FOR {url}\n".encode("utf-8")
    if url.endswith(".ttf"):
        return 200, b"\x00\x01\x00\x00FAKE_TTF_BYTES_" + url.encode("utf-8")
    if url.endswith(".html"):
        return 404, b""
    return 200, b"ok"


def test_catalog_metadata_only_and_coverage():
    catalog = load_font_catalog(reload=True)
    assert catalog["sourceRepo"] == "https://github.com/google/fonts"
    assert catalog["fontCount"] == 65
    assert set(catalog["licenses"]) == {"APACHE2", "OFL", "UFL"}
    assert {"serif", "sans-serif", "display", "handwriting", "monospace"}.issubset(set(catalog["categories"]))

    fonts = catalog["fonts"]
    assert sum(1 for f in fonts if f["isVariable"]) >= 40
    assert sum(1 for f in fonts if f["isMultilingual"]) >= 35
    assert len(list_catalog_fonts(category="serif")["fonts"]) >= 10
    assert len(list_catalog_fonts(script="arabic")["fonts"]) >= 4
    assert len(list_catalog_fonts(license_code="UFL")["fonts"]) >= 1
    assert len(list_catalog_fonts(query="playfair")["fonts"]) == 1

    # Ensure zero font binaries shipped in engines/media/data
    data_dir = Path(__file__).resolve().parent.parent / "engines" / "media" / "data"
    binaries = [p for p in data_dir.rglob("*") if p.suffix.lower() in {".ttf", ".otf", ".woff", ".woff2"}]
    assert binaries == []


def test_security_allowlist_and_traversal_rejection(tmp_path):
    assert is_safe_google_fonts_url("https://raw.githubusercontent.com/google/fonts/main/ofl/inter/OFL.txt")
    assert not is_safe_google_fonts_url("http://raw.githubusercontent.com/google/fonts/main/ofl/inter/OFL.txt")
    assert not is_safe_google_fonts_url("https://evil.example.com/google/fonts/main/ofl/inter/OFL.txt")
    assert not is_safe_google_fonts_url("https://raw.githubusercontent.com/google/fonts/main/../../etc/passwd")

    with pytest.raises(ValueError):
        safe_font_path(tmp_path, "evil", "inter", "OFL.txt")
    with pytest.raises(ValueError):
        safe_font_path(tmp_path, "ofl", "../escape", "OFL.txt")
    with pytest.raises(ValueError):
        safe_font_path(tmp_path, "ofl", "inter", "../../package.json")
    with pytest.raises(ValueError):
        safe_font_path(tmp_path, "ofl", "inter", "sub/file.ttf")


def test_on_demand_download_license_preservation_and_removal(tmp_path):
    catalog = load_font_catalog()["fonts"]
    for slug, expected_lic in (("inter", "OFL.txt"), ("permanentmarker", "LICENSE.txt"), ("ubuntu", "UFL.txt")):
        font = next(f for f in catalog if f["slug"] == slug)
        picked = [font["files"][0]]
        res = download_font_files(tmp_path, {**font, "files": picked}, fetcher=_mock_fetcher)
        assert res["entry"]["licenseFile"] == expected_lic
        lic = read_font_license(tmp_path, slug, fetcher=_mock_fetcher)
        assert lic["localCached"] is True
        assert lic["licenseFile"] == expected_lic
        assert "PRESERVED OFFICIAL LICENSE" in lic["text"]

    summary = summarize_installed(tmp_path)
    assert summary["familyCount"] == 3
    assert summary["fileCount"] == 3

    manifest = build_compliance_manifest(tmp_path)
    assert "Inter" in manifest["markdown"]
    assert "Permanent Marker" in manifest["markdown"]
    assert "Ubuntu" in manifest["markdown"]
    assert "`OFL.txt`" in manifest["markdown"]
    assert "`LICENSE.txt`" in manifest["markdown"]
    assert "`UFL.txt`" in manifest["markdown"]

    after = remove_cached_font(tmp_path, "inter")
    assert after["familyCount"] == 2

    prefs = save_preferences(tmp_path, ["playfairdisplay", "bad/slug"], [])
    assert prefs["favorites"] == ["playfairdisplay"]
    assert load_preferences(tmp_path)["favorites"] == ["playfairdisplay"]


def test_parse_metadata_pb_variable_and_rtl():
    sample_pb = '''
name: "Cairo"
designer: "Mohamed Gaber"
license: "OFL"
category: "DISPLAY"
date_added: "2016-06-06"
fonts {
  filename: "Cairo[slnt,wght].ttf"
  style: "normal"
  weight: 400
  full_name: "Cairo Regular"
  post_script_name: "Cairo-Regular"
  copyright: "Copyright 2022 Cairo Project Authors"
}
subsets: "arabic"
subsets: "latin"
subsets: "menu"
axes {
  tag: "wght"
  min_value: 200
  max_value: 1000
}
axes {
  tag: "slnt"
  min_value: -11
  max_value: 11
}
'''
    parsed = parse_metadata_pb(sample_pb, "ofl", "cairo", license_file="OFL.txt")
    assert parsed["family"] == "Cairo"
    assert parsed["category"] == "display"
    assert parsed["isVariable"] is True
    assert parsed["isMultilingual"] is True
    assert parsed["isRtl"] is True
    assert parsed["licenseFile"] == "OFL.txt"
    assert [a["tag"] for a in parsed["axes"]] == ["wght", "slnt"]
    assert 200 in parsed["weights"] and 900 in parsed["weights"]


def test_scene_graph_typography_fields_and_svg_render(tmp_path):
    scene = {
        "schemaVersion": "1.0.0",
        "id": "scn_typo_test",
        "kind": "graphic",
        "brandVersionId": "bv_typo",
        "canvas": {
            "width": 1080,
            "height": 1080,
            "aspectRatio": "1:1",
            "fps": 30,
            "durationMs": 0,
            "background": {"type": "solid", "value": "#111110"},
            "safeZonePreset": "square_clean",
        },
        "layers": [
            {
                "id": "lyr_headline",
                "type": "text",
                "role": "headline",
                "priority": 1,
                "visible": True,
                "geometry": {"x": 80, "y": 140, "width": 800, "height": 180, "rotation": 0, "opacity": 1, "zIndex": 1},
                "constraints": {"pinX": "left", "pinY": "top", "marginPx": {"top": 24, "right": 24, "bottom": 24, "left": 24}, "preserveAspect": True, "lockBrandToken": False},
                "style": {
                    "fill": "#FAF7F2",
                    "fontFamily": "Playfair Display",
                    "fontSize": 64,
                    "fontWeight": 700,
                    "fontStyle": "italic",
                    "letterSpacing": 2.5,
                    "textDirection": "ltr",
                    "fontLicense": "OFL (OFL.txt)",
                    "lineHeight": 1.15,
                    "align": "center",
                },
                "content": {"text": "Editorial Typography"},
            }
        ],
        "provenance": {"sourceTemplateId": "tpl_test", "contentHash": "abc12345"},
    }
    validated = validate_scene_graph(scene)
    svg_path = tmp_path / "typo_scene.svg"
    render_scene_to_svg(validated, str(svg_path))
    svg_text = svg_path.read_text(encoding="utf-8")
    assert 'font-family="Playfair Display"' in svg_text
    assert 'font-style="italic"' in svg_text
    assert 'letter-spacing="2.50"' in svg_text


def test_fonts_api_endpoints_and_auth_enforcement(tmp_path, monkeypatch):
    async def _run():
        test_db = tmp_path / "fonts_api_test.db"
        engine = create_async_engine(f"sqlite+aiosqlite:///{test_db.as_posix()}", future=True)
        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

        monkeypatch.setattr(db_mod, "engine", engine)
        monkeypatch.setattr(db_mod, "AsyncSessionLocal", session_factory)
        monkeypatch.setattr(settings, "MEDIA_STORAGE_ROOT", str(tmp_path))
        monkeypatch.setattr(settings, "SECRET_KEY", "unit-test-secret-key-at-least-32-chars-long!!")

        await db_mod.init_db()

        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            # Read-only catalog works without auth
            cat = await client.get("/api/v1/fonts?category=serif")
            assert cat.status_code == 200
            assert cat.json()["data"]["fontCount"] >= 10

            # Installed list works without auth
            inst = await client.get("/api/v1/fonts/installed")
            assert inst.status_code == 200
            assert inst.json()["data"]["familyCount"] == 0

            # Mutating download endpoint enforces auth
            unauth = await client.post("/api/v1/fonts/download", json={"slug": "inter", "files": [{"filename": "Inter[opsz,wght].ttf"}]})
            assert unauth.status_code in (401, 403)

            # Invalid traversal filename rejected
            bad = await client.get("/api/v1/fonts/file/ofl/inter/..%2F..%2Fsecret.txt")
            assert bad.status_code in (400, 404)

            # Register user & verify prefs persistence
            reg = await client.post(
                "/api/v1/auth/register",
                json={"email": f"typo_{uuid.uuid4().hex[:6]}@example.com", "password": "StrongPassword!123", "full_name": "Typo Tester"},
            )
            assert reg.status_code in (200, 201), reg.text
            token = reg.json()["data"]["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            put_pref = await client.put("/api/v1/fonts/preferences", headers=headers, json={"favorites": ["inter", "lora"], "customFonts": []})
            assert put_pref.status_code == 200
            get_pref = await client.get("/api/v1/fonts/preferences")
            assert get_pref.json()["data"]["favorites"] == ["inter", "lora"]

        await engine.dispose()

    asyncio.run(_run())
