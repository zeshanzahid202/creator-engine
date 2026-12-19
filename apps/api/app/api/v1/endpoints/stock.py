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
from fastapi.responses import Response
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
