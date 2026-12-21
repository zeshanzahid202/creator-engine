"""
Creator Engine — Complete Clean-Room Image Studio Endpoints (`/api/v1/images`)
Integrates OpenCV deterministic image processing with Asset Library, Export records, and SceneGraph.
"""

from __future__ import annotations

import copy
import json
import os
import uuid
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.core.storage_security import resolve_safe_storage_path, sanitize_filename, validate_image_magic_bytes
from app.models.business import UsageEvent
from app.models.creative import SceneDocument, SceneRevision
from app.models.editing import Export
from app.models.projects import MediaAsset, Project
from app.schemas.common import APIResponse
from engines.enhancement.image_studio import inspect_image_metadata, process_image_pipeline
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import compute_scene_hash
from engines.reflow.scene_graph import validate_scene_graph

router = APIRouter()

ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


class CropSpec(BaseModel):
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    width: int = Field(ge=1)
    height: int = Field(ge=1)


class ImageProcessRequest(BaseModel):
    crop: Optional[CropSpec] = None
    resize_width: Optional[int] = Field(default=None, ge=16, le=4096)
    resize_height: Optional[int] = Field(default=None, ge=16, le=4096)
    rotate_deg: float = 0.0
    flip: str = "none"  # none | horizontal | vertical | both
    brightness: float = Field(default=0.0, ge=-100.0, le=100.0)
    contrast: float = Field(default=1.0, ge=0.2, le=3.0)
    saturation: float = Field(default=1.0, ge=0.0, le=3.0)
    temperature: float = Field(default=0.0, ge=-100.0, le=100.0)
    filter_preset: str = "none"  # none | grayscale | sepia | sharpen | blur | vintage | brand_tint
    brand_hex: Optional[str] = None
    aspect_ratio: str = "keep"  # keep | 1:1 | 4:5 | 9:16 | 16:9
    aspect_mode: str = "crop"  # crop | pad
    upscale_2x: bool = False
    remove_background: bool = False
    strip_metadata: bool = True
    quality: int = Field(default=90, ge=10, le=100)
    format: str = "png"  # png | jpeg | webp
    save_to_assets: bool = True
    output_name: Optional[str] = None


@router.get("/assets", response_model=APIResponse[list[Dict[str, Any]]], summary="List Workspace Image Assets")
async def list_image_assets(
    workspace_id: str,
    project_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    conds = [MediaAsset.workspace_id == workspace_id]
    if project_id:
        conds.append(MediaAsset.project_id == project_id)
    rows = (await db.execute(select(MediaAsset).where(*conds).order_by(desc(MediaAsset.created_at)))).scalars().all()
    items = []
    for row in rows:
        ext = os.path.splitext(row.file_name or "")[1].lower()
        if (row.mime_type or "").startswith("image/") or ext in ALLOWED_IMAGE_EXTS:
            items.append({
                "id": row.id,
                "workspace_id": row.workspace_id,
                "project_id": row.project_id,
                "file_name": row.file_name,
                "mime_type": row.mime_type,
                "file_size_bytes": row.file_size_bytes,
                "width": row.width,
                "height": row.height,
                "aspect_ratio": row.aspect_ratio,
                "status": row.status,
                "stream_url": f"/api/v1/media/{row.id}/stream",
            })
    return APIResponse(data=items)


@router.post("/upload", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Upload Validated Raster Image to Asset Library")
async def upload_image_asset(
    workspace_id: str = Form(...),
    project_id: Optional[str] = Form(None),
    rights_confirmed: bool = Form(True),
    file: UploadFile = File(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not rights_confirmed:
        raise HTTPException(status_code=400, detail="Asset rights must be confirmed.")
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot upload image assets.")

    if project_id:
        proj = (await db.execute(select(Project).where(Project.id == project_id))).scalar_one_or_none()
        if not proj or proj.workspace_id != workspace_id:
            raise HTTPException(status_code=403, detail="Project does not belong to target workspace.")

    safe_name = sanitize_filename(file.filename, default="image.png")
    _, ext = os.path.splitext(safe_name)
    if ext.lower() not in ALLOWED_IMAGE_EXTS:
        raise HTTPException(status_code=400, detail=f"Unsupported image extension '{ext}'. Supported: PNG, JPEG, WEBP.")

    data = await file.read(25 * 1024 * 1024 + 1)
    if len(data) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image exceeds 25 MB limit.")
    if not validate_image_magic_bytes(data[:64], ext):
        raise HTTPException(status_code=400, detail="File header failed raster image magic-byte check.")

    from engines.security.guards import inspect_image_dimensions
    try:
        inspect_image_dimensions(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    asset_id = str(uuid.uuid4())
    dest_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, os.path.join(workspace_id, asset_id))
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = resolve_safe_storage_path(dest_dir, f"img_{asset_id[:8]}{ext.lower()}")
    with open(dest_path, "wb") as fh:
        fh.write(data)

    import asyncio
    meta = await asyncio.to_thread(inspect_image_metadata, dest_path)
    mime = "image/webp" if ext.lower() == ".webp" else ("image/jpeg" if ext.lower() in (".jpg", ".jpeg") else "image/png")

    asset = MediaAsset(
        id=asset_id,
        workspace_id=workspace_id,
        project_id=project_id,
        uploaded_by_id=user.user_id,
        file_name=safe_name,
        file_path=dest_path.replace("\\", "/"),
        file_size_bytes=len(data),
        mime_type=mime,
        width=meta["width"],
        height=meta["height"],
        aspect_ratio=meta["aspect_label"],
        status="ready",
        rights_confirmed=True,
    )
    db.add(asset)
    db.add(UsageEvent(id=str(uuid.uuid4()), workspace_id=workspace_id, event_type="storage_bytes", quantity=float(len(data)), unit="bytes"))
    await db.commit()
    await db.refresh(asset)
    return APIResponse(
        data={
            "id": asset.id,
            "file_name": asset.file_name,
            "mime_type": asset.mime_type,
            "metadata": meta,
            "stream_url": f"/api/v1/media/{asset.id}/stream",
        },
        message="Image uploaded and verified cleanly.",
    )


@router.get("/{asset_id}/metadata", response_model=APIResponse[Dict[str, Any]], summary="Inspect Raster Image Metadata")
async def get_image_metadata(
    asset_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == asset_id))).scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Image asset not found.")
    await get_user_workspace_role(asset.workspace_id, user, db)
    safe_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    return APIResponse(data=inspect_image_metadata(safe_path))


@router.post("/{asset_id}/process", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Process & Export Raster Image")
async def process_image_asset(
    asset_id: str,
    req: ImageProcessRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == asset_id))).scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Source image asset not found.")
    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    out_fmt = req.format.lower().lstrip(".")
    if out_fmt == "jpg":
        out_fmt = "jpeg"
    if req.remove_background and out_fmt == "jpeg":
        out_fmt = "png"  # Preserve RGBA transparency

    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(asset.workspace_id, "images"))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(sanitize_filename(req.output_name or asset.file_name, default="edited_image"))[0][:48]
    exp_id = str(uuid.uuid4())
    ext = "webp" if out_fmt == "webp" else ("jpg" if out_fmt == "jpeg" else "png")
    out_name = f"{stem}_{exp_id[:6]}.{ext}"
    out_path = resolve_safe_storage_path(out_dir, out_name)

    try:
        ops = req.model_dump()
        ops["format"] = out_fmt
        import asyncio
        result = await asyncio.to_thread(process_image_pipeline, src_path, out_path, ops)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    from app.core.dependencies import resolve_workspace_project_id
    resolved_proj_id = await resolve_workspace_project_id(asset.workspace_id, asset.project_id, user.user_id, db)
    exp = Export(
        id=exp_id,
        workspace_id=asset.workspace_id,
        project_id=resolved_proj_id,
        file_name=out_name,
        file_path=out_path.replace("\\", "/"),
        file_size_bytes=result["file_size_bytes"],
        target_platform="image_studio",
        download_url=f"/api/v1/images/exports/{exp_id}/download",
    )
    db.add(exp)
    db.add(UsageEvent(id=str(uuid.uuid4()), workspace_id=asset.workspace_id, event_type="image_export", quantity=1.0, unit=out_fmt))

    new_asset_id = None
    if req.save_to_assets:
        new_asset_id = str(uuid.uuid4())
        mime = "image/webp" if out_fmt == "webp" else ("image/jpeg" if out_fmt == "jpeg" else "image/png")
        db.add(
            MediaAsset(
                id=new_asset_id,
                workspace_id=asset.workspace_id,
                project_id=asset.project_id,
                uploaded_by_id=user.user_id,
                file_name=out_name,
                file_path=out_path.replace("\\", "/"),
                file_size_bytes=result["file_size_bytes"],
                mime_type=mime,
                width=result["width"],
                height=result["height"],
                status="ready",
                rights_confirmed=True,
            )
        )

    await db.commit()
    return APIResponse(
        data={
            **result,
            "export_id": exp_id,
            "saved_asset_id": new_asset_id,
            "download_url": f"/api/v1/images/exports/{exp_id}/download",
        },
        message=f"Image exported as {out_fmt.upper()} ({result['width']}x{result['height']}).",
    )


@router.get("/exports/{export_id}/download", summary="Download Processed Image Export")
async def download_image_export(
    export_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    exp = (await db.execute(select(Export).where(Export.id == export_id))).scalar_one_or_none()
    if not exp:
        raise HTTPException(status_code=404, detail="Image export not found.")
    await get_user_workspace_role(exp.workspace_id, user, db)
    safe_path = resolve_safe_storage_path(settings.STORAGE_EXPORTS, exp.file_path)
    if not os.path.isfile(safe_path):
        raise HTTPException(status_code=404, detail="Image export missing from disk.")
    return FileResponse(safe_path, filename=exp.file_name)


@router.post("/{asset_id}/insert-to-scene/{scene_id}", response_model=APIResponse[Dict[str, Any]], summary="Insert Processed Image Asset into SceneGraph")
async def insert_image_into_scene(
    asset_id: str,
    scene_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == asset_id))).scalar_one_or_none()
    scene_doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not asset or not scene_doc:
        raise HTTPException(status_code=404, detail="Image asset or scene not found.")
    if asset.workspace_id != scene_doc.workspace_id:
        raise HTTPException(status_code=403, detail="Cross-workspace asset insertion forbidden.")
    role = await get_user_workspace_role(scene_doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    scene_dict = json.loads(scene_doc.scene_json)
    cw = scene_dict["canvas"]["width"]
    ch = scene_dict["canvas"]["height"]
    max_z = max((l.get("geometry", {}).get("zIndex", 0) for l in scene_dict.get("layers", [])), default=1)
    updated_hero = False
    for lyr in scene_dict.get("layers", []):
        if lyr.get("type") == "image" and lyr.get("role") == "hero_media":
            lyr.setdefault("content", {})["assetId"] = asset.id
            lyr["content"]["text"] = asset.file_name
            updated_hero = True
            break
    if not updated_hero:
        scene_dict["layers"].append({
            "id": f"img_{uuid.uuid4().hex[:8]}",
            "type": "image",
            "role": "hero_media",
            "priority": len(scene_dict["layers"]) + 1,
            "visible": True,
            "locked": False,
            "geometry": {
                "x": round(cw * 0.1, 1),
                "y": round(ch * 0.48, 1),
                "width": round(cw * 0.8, 1),
                "height": round(ch * 0.34, 1),
                "rotation": 0.0,
                "opacity": 1.0,
                "zIndex": max_z + 1,
            },
            "constraints": {
                "pinX": "center",
                "pinY": "middle",
                "marginPx": {"top": 24, "right": 24, "bottom": 24, "left": 24},
                "preserveAspect": True,
                "lockBrandToken": False,
            },
            "style": {"fill": "$dna.color.surface", "clipMask": "rounded"},
            "content": {"text": asset.file_name, "assetId": asset.id},
        })

    validated = validate_scene_graph(copy.deepcopy(scene_dict)).model_dump()
    qg = evaluate_scene_quality(validated)
    validated["provenance"]["qualityGateScore"] = qg["score"]
    validated["provenance"]["contentHash"] = compute_scene_hash(validated)

    scene_doc.current_version_no += 1
    scene_doc.scene_json = json.dumps(validated)
    scene_doc.quality_score = qg["score"]
    db.add(
        SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=scene_doc.id,
            workspace_id=scene_doc.workspace_id,
            version_no=scene_doc.current_version_no,
            scene_json=scene_doc.scene_json,
            content_hash=validated["provenance"]["contentHash"],
            change_summary=f"Inserted image {asset.file_name}",
            created_by_id=user.user_id,
        )
    )
    await db.commit()
    return APIResponse(data={"scene_id": scene_doc.id, "asset_id": asset.id, "version_no": scene_doc.current_version_no}, message="Inserted image into SceneGraph layer.")
