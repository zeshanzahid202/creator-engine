"""
Creator Engine — TypeVault Curated Offline Fonts API (`/api/v1/fonts`)
Matches `packages/sdk/src/index.ts` font client contract 1:1.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.core.dependencies import AuthenticatedUser, get_current_user
from engines.media.font_library import get_font_mime_type
from engines.security.guards import redact_secrets
from engines.media.typevault import (
    EDITORIAL_TYPE_LAYOUTS,
    FONT_PAIRING_PRESETS,
    download_font,
    export_font_manifest,
    get_font_license,
    get_preferences,
    list_fonts,
    list_installed_summary,
    lookup_font_from_github,
    remove_font,
    resolve_cached_font_file,
    save_preferences,
)

router = APIRouter()


class FontLookupRequest(BaseModel):
    query: str


class FontPreferencesRequest(BaseModel):
    favorites: List[str] = []
    customFonts: List[Dict[str, Any]] = []


@router.get("", summary="List Curated TypeVault Google Fonts Catalog")
async def get_fonts_catalog(
    category: Optional[str] = None,
    script: Optional[str] = None,
    license: Optional[str] = None,
    q: Optional[str] = None,
):
    return {"success": True, "data": list_fonts(category=category, script=script, license_name=license, q=q)}


@router.get("/installed", summary="List Locally Cached TypeVault Font Families")
async def get_installed_fonts():
    return {"success": True, "data": list_installed_summary()}


@router.get("/file/{license_dir}/{slug}/{filename}", summary="Serve Cached Font Binary or Preserved License File")
async def serve_font_file(license_dir: str, slug: str, filename: str):
    try:
        path = resolve_cached_font_file(license_dir, slug, filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FileResponse(path=str(path), media_type=get_font_mime_type(path.name), filename=path.name)


@router.get("/license/{slug}", summary="Read Preserved or Upstream Font License Text")
async def read_font_license(
    slug: str,
    licenseDir: Optional[str] = None,
    licenseFile: Optional[str] = None,
):
    try:
        data = await get_font_license(slug, license_dir=licenseDir, license_file=licenseFile)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"success": True, "data": data}


@router.post("/download", summary="Download Selected Font Weights and Preserve Official License")
async def download_font_endpoint(
    payload: Dict[str, Any],
    user: AuthenticatedUser = Depends(get_current_user),
):
    _ = user
    try:
        res = await download_font(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Font download failed: {redact_secrets(exc)}") from exc
    return {"success": True, "data": res}


@router.delete("/remove/{slug}", summary="Remove Cached Font Family or Single Weight File")
async def remove_font_endpoint(
    slug: str,
    filename: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
):
    _ = user
    try:
        res = remove_font(slug, filename=filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"success": True, "data": res}


@router.post("/lookup", summary="Lookup Any Font Family from google/fonts METADATA.pb")
async def lookup_font_endpoint(
    req: FontLookupRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    _ = user
    try:
        res = await lookup_font_from_github(req.query)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"success": True, "data": res}


@router.get("/export-manifest", summary="Export TypeVault Font License Compliance Summary")
async def export_manifest_endpoint():
    return {"success": True, "data": export_font_manifest()}


@router.get("/preferences", summary="Get TypeVault Favorites and Imported Families")
async def get_font_preferences():
    return {"success": True, "data": get_preferences()}


@router.put("/preferences", summary="Save TypeVault Favorites and Imported Families")
async def put_font_preferences(
    req: FontPreferencesRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    _ = user
    return {"success": True, "data": save_preferences(req.model_dump())}


@router.get("/pairings", summary="List Curated Professional Font Pairing Presets")
async def get_font_pairings():
    return {"success": True, "data": FONT_PAIRING_PRESETS}


@router.get("/layouts", summary="List Editable Editorial Typography Layouts")
async def get_typography_layouts():
    return {"success": True, "data": EDITORIAL_TYPE_LAYOUTS}
