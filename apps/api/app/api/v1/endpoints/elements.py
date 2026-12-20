"""
Creator Engine — Creative Elements Library Endpoints (`/api/v1/elements`)
Serves clean-room CC0 icons/vectors, shapes/illustrations, lines/frames, patterns/textures,
backgrounds, gradients, stickers, decorative graphics, and editable typography compositions.
"""

from __future__ import annotations

import os
import tempfile
import uuid
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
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
from app.core.storage_security import resolve_safe_storage_path
from app.models.projects import MediaAsset
from app.schemas.common import APIResponse
from engines.media.creative_elements import (
    CREATIVE_ELEMENTS_CATALOG,
    build_element_svg,
    get_creative_element,
    list_creative_elements,
    materialize_element_asset,
)
from engines.media.library_state import record_license_entry, record_recent_item

router = APIRouter()


class ElementImportRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    format: str = "png"  # png | svg


@router.get("", response_model=APIResponse[Dict[str, Any]], summary="Search & Filter Built-In CC0 Creative Elements")
async def list_elements_endpoint(
    category: str = Query(default="all"),
    style: str = Query(default="all"),
    orientation: str = Query(default="all"),
    q: str = Query(default=""),
):
    return APIResponse(data=list_creative_elements(category=category, style=style, orientation=orientation, query=q))


@router.get("/{element_id}", response_model=APIResponse[Dict[str, Any]], summary="Get Single Creative Element Details")
async def get_element_endpoint(element_id: str):
    try:
        item = get_creative_element(element_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return APIResponse(data=item)


@router.get("/{element_id}/preview", summary="Render Deterministic PNG or SVG Preview for a Creative Element")
async def preview_element_endpoint(
    element_id: str,
    format: str = Query(default="png"),
):
    try:
        get_creative_element(element_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    fmt = format.lower().strip()
    if fmt == "svg":
        svg_text = build_element_svg(element_id)
        return Response(content=svg_text.encode("utf-8"), media_type="image/svg+xml")

    with tempfile.TemporaryDirectory(prefix="ce_elem_") as tmp_dir:
        out_path = materialize_element_asset(element_id, tmp_dir, fmt="png")
        payload = out_path.read_bytes()
    return Response(content=payload, media_type="image/png")


@router.post("/{element_id}/import", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Materialize Creative Element into Workspace Assets")
async def import_element_endpoint(
    element_id: str,
    req: ElementImportRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        el = get_creative_element(element_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    fmt = "svg" if req.format.lower().strip() == "svg" else "png"
    out_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, os.path.join(req.workspace_id, "elements"))
    os.makedirs(out_dir, exist_ok=True)
    # Materialize both SVG and PNG so vector and OpenCV raster exports work interchangeably
    svg_path = materialize_element_asset(element_id, out_dir, fmt="svg")
    png_path = materialize_element_asset(element_id, out_dir, fmt="png")
    chosen_path = svg_path if fmt == "svg" else png_path

    asset_id = str(uuid.uuid4())
    proj_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)
    file_size = os.path.getsize(chosen_path)
    mime = "image/svg+xml" if fmt == "svg" else "image/png"

    db.add(
        MediaAsset(
            id=asset_id,
            workspace_id=req.workspace_id,
            project_id=proj_id,
            uploaded_by_id=user.user_id,
            file_name=chosen_path.name,
            file_path=str(chosen_path).replace("\\", "/"),
            file_size_bytes=file_size,
            mime_type=mime,
            media_type="image",
            width=int(el["width"]),
            height=int(el["height"]),
            thumbnail_path=str(png_path).replace("\\", "/"),
            source_type="creative_element",
            status="ready",
            rights_confirmed=True,
        )
    )
    await db.commit()

    record_license_entry(
        req.workspace_id,
        {
            "asset_id": asset_id,
            "title": el["title"],
            "kind": f"element/{el['category']}",
            "source": el["source"],
            "license": el["license"],
            "author": el["author"],
            "commercial_use": True,
        },
    )
    record_recent_item(
        req.workspace_id,
        {
            "id": el["id"],
            "itemType": "element",
            "title": el["title"],
            "category": el["category"],
            "previewUrl": el["preview_url"],
            "license": el["license"],
        },
    )

    return APIResponse(
        data={
            "id": asset_id,
            "element_id": el["id"],
            "asset_ref": f"element://{el['id']}",
            "workspace_id": req.workspace_id,
            "project_id": proj_id,
            "file_name": chosen_path.name,
            "mime_type": mime,
            "file_size_bytes": file_size,
            "stream_url": f"/api/v1/media/{asset_id}/stream",
            "license": el["license"],
            "author": el["author"],
        },
        message=f"Imported creative element '{el['title']}'.",
    )
