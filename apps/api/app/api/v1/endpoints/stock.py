"""
Creator Engine — Clean-Room Stock Media Library API (`/api/v1/stock`)
Serves original clean-room CC0/UniEraX procedural stock photography textures, SVG UI vector badges,
and synthesized 44.1 kHz stereo WAV audio beds, and imports them directly into workspace MediaAssets.
"""

from __future__ import annotations

import os
import shutil
import tempfile
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.core.database import get_db
from app.core.dependencies import (
    AuthenticatedUser,
    get_current_user,
    get_user_workspace_role,
    resolve_workspace_project_id,
)
from app.core.storage_security import resolve_safe_storage_path, to_relative_storage_path
from app.models.projects import MediaAsset
from app.schemas.common import APIResponse
from engines.media.starter_packs import (
    export_starter_pack_zip,
    get_pack_item_file,
    install_starter_pack,
    list_starter_packs,
    remove_starter_pack,
    verify_starter_pack,
)
from engines.media.stock_library import get_stock_item, list_stock_items, materialize_stock_asset

router = APIRouter()


class ImportStockRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None


def _get_stock_cache_dir() -> Path:
    base = settings.STORAGE_TEMPORARY or tempfile.gettempdir()
    cache = Path(base) / "_stock_cache"
    cache.mkdir(parents=True, exist_ok=True)
    return cache


@router.get("", response_model=APIResponse[List[Dict[str, Any]]], summary="List Built-In Clean-Room Stock Media")
async def list_stock_catalog(kind: str = "all", q: str = ""):
    return APIResponse(data=list_stock_items(kind=kind, query=q))


@router.get("/packs", response_model=APIResponse[List[Dict[str, Any]]], summary="List Optional Content-Addressed Starter Packs")
async def list_packs():
    return APIResponse(data=list_starter_packs(_get_stock_cache_dir()))


@router.post("/packs/{pack_id}/install", response_model=APIResponse[Dict[str, Any]], summary="Install & Verify Optional Starter Pack")
async def install_pack(pack_id: str, user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    try:
        return APIResponse(data=install_starter_pack(pack_id, _get_stock_cache_dir()))
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Starter pack '{pack_id}' not found.")


@router.get("/packs/{pack_id}/verify", response_model=APIResponse[Dict[str, Any]], summary="Verify Starter Pack SHA-256 Integrity")
async def verify_pack(pack_id: str):
    try:
        return APIResponse(data=verify_starter_pack(pack_id, _get_stock_cache_dir()))
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Starter pack '{pack_id}' not found.")


@router.delete("/packs/{pack_id}", response_model=APIResponse[Dict[str, Any]], summary="Remove Installed Starter Pack From Disk")
async def delete_pack(pack_id: str, user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    try:
        return APIResponse(data=remove_starter_pack(pack_id, _get_stock_cache_dir()))
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Starter pack '{pack_id}' not found.")


@router.get("/packs/{pack_id}/export", summary="Export Verified Starter Pack ZIP")
async def export_pack(pack_id: str):
    try:
        out_zip = _get_stock_cache_dir() / "starter_packs" / f"{pack_id}.zip"
        export_starter_pack_zip(pack_id, _get_stock_cache_dir(), out_zip)
        return FileResponse(path=str(out_zip), media_type="application/zip", filename=f"{pack_id}.zip")
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Starter pack '{pack_id}' not found.")


@router.get("/packs/{pack_id}/items/{item_id}/preview", summary="Preview Starter Pack Item Bytes")
async def preview_pack_item(pack_id: str, item_id: str):
    try:
        item, fpath = get_pack_item_file(pack_id, item_id, _get_stock_cache_dir())
        return FileResponse(path=str(fpath), media_type=item["mime_type"], filename=item["file_name"])
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.post("/packs/{pack_id}/items/{item_id}/import", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Import Starter Pack Item Into Workspace MediaAssets")
async def import_pack_item(
    pack_id: str,
    item_id: str,
    payload: ImportStockRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(payload.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to import pack items.")
    try:
        item, src_path = get_pack_item_file(pack_id, item_id, _get_stock_cache_dir())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    proj_id = await resolve_workspace_project_id(payload.workspace_id, payload.project_id, user.user_id, db)
    asset_id = str(uuid.uuid4())
    safe_name = f"pack_{asset_id[:8]}_{item['file_name']}"
    dest_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, os.path.join(payload.workspace_id, safe_name))
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
    shutil.copy2(str(src_path), dest_path)

    size_bytes = os.path.getsize(dest_path)
    rel_storage = to_relative_storage_path(dest_path, settings.MEDIA_STORAGE_ROOT)
    asset = MediaAsset(
        id=asset_id,
        workspace_id=payload.workspace_id,
        project_id=proj_id,
        uploaded_by_id=user.user_id,
        file_name=item["file_name"],
        file_path=rel_storage,
        mime_type=item["mime_type"],
        file_size_bytes=size_bytes,
        width=item.get("width"),
        height=item.get("height"),
        duration_seconds=item.get("duration_seconds"),
        status="ready",
        rights_confirmed=True,
    )
    db.add(asset)
    await db.commit()
    return APIResponse(
        data={
            "id": asset_id,
            "workspace_id": payload.workspace_id,
            "project_id": proj_id,
            "file_name": item["file_name"],
            "mime_type": item["mime_type"],
            "file_size_bytes": size_bytes,
            "duration_seconds": item.get("duration_seconds"),
            "license": item["license"],
            "stream_url": f"/api/v1/media/{asset_id}/stream",
        }
    )


@router.get("/{stock_id}/preview", summary="Preview Built-In Stock Asset Bytes")
async def preview_stock_asset(stock_id: str):
    try:
        item = get_stock_item(stock_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Stock item not found.")
    asset_path = materialize_stock_asset(stock_id, _get_stock_cache_dir())
    return Response(
        content=asset_path.read_bytes(),
        media_type=item["mime_type"],
        headers={"Cache-Control": "public, max-age=3600"},
    )


@router.post(
    "/{stock_id}/import",
    response_model=APIResponse[Dict[str, Any]],
    status_code=status.HTTP_201_CREATED,
    summary="Import Stock Media Asset into Workspace MediaLibrary",
)
async def import_stock_to_workspace(
    stock_id: str,
    payload: ImportStockRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(payload.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    try:
        item = get_stock_item(stock_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="Stock item not found.")

    proj_id = await resolve_workspace_project_id(payload.workspace_id, payload.project_id, user.user_id, db)
    cached = materialize_stock_asset(stock_id, _get_stock_cache_dir())

    dest_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, payload.workspace_id)
    os.makedirs(dest_dir, exist_ok=True)
    asset_id = str(uuid.uuid4())
    dest_name = f"stock_{asset_id[:8]}_{item['file_name']}"
    dest_path = resolve_safe_storage_path(dest_dir, dest_name)
    shutil.copy2(cached, dest_path)

    rel_storage = to_relative_storage_path(dest_path, settings.MEDIA_STORAGE_ROOT)
    size_bytes = os.path.getsize(dest_path)

    asset = MediaAsset(
        id=asset_id,
        workspace_id=payload.workspace_id,
        project_id=proj_id,
        uploaded_by_id=user.user_id,
        file_name=item["file_name"],
        file_path=rel_storage,
        mime_type=item["mime_type"],
        file_size_bytes=size_bytes,
        width=item.get("width"),
        height=item.get("height"),
        duration_seconds=item.get("duration_seconds"),
        aspect_ratio=item.get("aspect_ratio"),
        status="ready",
        rights_confirmed=True,
    )
    db.add(asset)
    await db.commit()

    return APIResponse(
        data={
            "id": asset_id,
            "workspace_id": payload.workspace_id,
            "project_id": proj_id,
            "file_name": item["file_name"],
            "mime_type": item["mime_type"],
            "file_size_bytes": size_bytes,
            "width": item.get("width"),
            "height": item.get("height"),
            "duration_seconds": item.get("duration_seconds"),
            "aspect_ratio": item.get("aspect_ratio"),
            "status": "ready",
            "stream_url": f"/api/v1/media/{asset_id}/stream",
            "stock_license": item["license"],
        }
    )
