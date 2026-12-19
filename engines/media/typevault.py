"""
Creator Engine — TypeVault Store-Scoped Facade (`engines.media.typevault`)
Delegates all catalog filtering, METADATA.pb parsing, security path/URL
validation, on-demand font downloads, license preservation, and manifest
generation to the canonical `engines.media.font_library` module so zero
typography logic is duplicated across the backend.
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any, Dict, Optional

from engines.media.font_library import (
    build_compliance_manifest,
    download_font_files,
    list_catalog_fonts,
    load_font_catalog,
    load_preferences,
    lookup_font_from_github as lookup_font_catalog_entry,
    read_font_license,
    remove_cached_font,
    safe_font_path,
    save_preferences as save_font_preferences,
    summarize_installed,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]


def _get_store_dir() -> Path:
    """Resolve isolated TypeVault storage directory, honoring env & test overrides."""
    env_dir = os.getenv("TYPEVAULT_STORE_DIR", "").strip()
    if env_dir:
        root = Path(env_dir)
    else:
        try:
            from app.config.settings import settings

            root = Path(settings.MEDIA_STORAGE_ROOT) / "typevault"
        except Exception:
            root = _REPO_ROOT / "storage" / "typevault"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _fonts_dir() -> Path:
    d = _get_store_dir() / "fonts"
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_catalog() -> Dict[str, Any]:
    return load_font_catalog()


def list_fonts(
    category: Optional[str] = None,
    script: Optional[str] = None,
    license_name: Optional[str] = None,
    q: Optional[str] = None,
) -> Dict[str, Any]:
    return list_catalog_fonts(
        category=category or "all",
        script=script or "all",
        license_code=license_name or "all",
        query=q or "",
    )


def list_installed_summary() -> Dict[str, Any]:
    return summarize_installed(_fonts_dir())


async def download_font(payload: Dict[str, Any]) -> Dict[str, Any]:
    return await asyncio.to_thread(download_font_files, _fonts_dir(), payload)


def remove_font(slug: str, filename: Optional[str] = None) -> Dict[str, Any]:
    try:
        summary = remove_cached_font(_fonts_dir(), slug, filename=filename)
    except FileNotFoundError:
        summary = summarize_installed(_fonts_dir())
    return {"ok": True, "summary": summary}


def resolve_cached_font_file(license_dir: str, slug: str, filename: str) -> Path:
    target = safe_font_path(_fonts_dir(), license_dir, slug, filename)
    if not target.is_file():
        raise FileNotFoundError("Cached font file not found.")
    return target


async def get_font_license(
    slug: str,
    license_dir: Optional[str] = None,
    license_file: Optional[str] = None,
) -> Dict[str, Any]:
    return await asyncio.to_thread(
        read_font_license,
        _fonts_dir(),
        slug,
        license_dir=license_dir,
        license_file=license_file,
    )


async def lookup_font_from_github(query: str) -> Dict[str, Any]:
    font = await asyncio.to_thread(lookup_font_catalog_entry, query)
    if not font:
        raise FileNotFoundError(f"Font family '{query}' not found in google/fonts (ofl/apache/ufl).")
    return {"ok": True, "font": font}


def export_font_manifest() -> Dict[str, Any]:
    return build_compliance_manifest(_fonts_dir())


def get_preferences() -> Dict[str, Any]:
    return load_preferences(_get_store_dir())


def save_preferences(prefs: Dict[str, Any]) -> Dict[str, Any]:
    clean = save_font_preferences(
        _get_store_dir(),
        favorites=list(prefs.get("favorites") or []),
        custom_fonts=list(prefs.get("customFonts") or []),
    )
    return {"ok": True, "prefs": clean}
