"""
Creator Engine — SceneGraph v1.0 Studio, Versioning, Reflow, QualityGate & Export Endpoints (`/api/v1/scenes`)
"""

import asyncio
import copy
import json
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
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
from app.models.creative import BrandDNAVersion, SceneDocument, SceneRevision
from app.models.editing import Export
from app.models.projects import MediaAsset, Project
from app.schemas.common import APIResponse
from engines.quality.brand_dna import validate_brand_dna
from engines.quality.quality_gate import apply_quality_auto_fixes, evaluate_scene_quality
from engines.reflow.reflow_solver import compute_scene_hash, get_scene_templates, reflow_scene_graph
from engines.reflow.scene_graph import SceneGraphValidationError, validate_scene_graph
from engines.reflow.scene_ops import (
    add_scene_page,
    align_layers,
    apply_boolean_op_to_scene,
    delete_scene_page,
    duplicate_scene,
    group_layers,
    recolor_scene_layers,
    reorder_layer_z,
    reorder_scene_pages,
    ungroup_layer,
    update_scene_page,
)
from engines.reflow.vector_ops import generate_wcag_palette, import_svg_to_layers, trace_raster_to_vector_layers
from engines.rendering.creative_renderer import (
    build_creative_zip_package,
    render_scene_raster,
    render_scene_to_pdf,
    render_scene_to_svg,
)
from engines.rendering.office_exporter import export_scene_to_pptx

router = APIRouter()


class SceneCreateRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    brand_version_id: Optional[str] = None
    title: str = Field(..., min_length=1, max_length=255)
    template_id: Optional[str] = "tpl_product_launch"
    scene: Optional[Dict[str, Any]] = None


class SceneUpdateRequest(BaseModel):
    title: Optional[str] = None
    brand_version_id: Optional[str] = None
    scene: Dict[str, Any]
    change_summary: str = "Updated canvas composition"


class SceneReflowRequest(BaseModel):
    target_aspect: str
    target_safe_zone: Optional[str] = None
    persist: bool = True


class SceneExportRequest(BaseModel):
    formats: List[str] = Field(default_factory=lambda: ["png", "svg"])
    include_zip: bool = False
    page_index: Optional[int] = None


async def _load_brand_dna(brand_version_id: Optional[str], workspace_id: str, db: AsyncSession):
    if not brand_version_id:
        return None
    bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == brand_version_id))).scalar_one_or_none()
    if not bv or bv.workspace_id != workspace_id:
        raise HTTPException(status_code=404, detail="Referenced BrandDNA version not found in workspace.")
    return validate_brand_dna(json.loads(bv.dna_json))


async def _resolve_scene_asset_paths(scene_dict: Dict[str, Any], workspace_id: str, db: AsyncSession) -> Dict[str, str]:
    import tempfile
    from engines.media.stock_library import STOCK_CATALOG, materialize_stock_asset
    from engines.media.creative_elements import materialize_element_asset

    paths: Dict[str, str] = {}
    asset_ids: List[str] = []
    all_layer_lists: List[List[Dict[str, Any]]] = [scene_dict.get("layers", [])]
    for pg in scene_dict.get("pages") or []:
        if isinstance(pg, dict) and isinstance(pg.get("layers"), list):
            all_layer_lists.append(pg["layers"])

    for lyr_list in all_layer_lists:
        for lyr in lyr_list:
            aid = (lyr.get("content") or {}).get("assetId")
            if aid and isinstance(aid, str) and aid not in asset_ids:
                asset_ids.append(aid)
    if not asset_ids:
        return paths

    stock_ids = {s["id"] for s in STOCK_CATALOG}
    builtin_cache_dir = resolve_safe_storage_path(settings.STORAGE_TEMPORARY, "builtin_render_cache")
    os.makedirs(builtin_cache_dir, exist_ok=True)

    db_refs: List[str] = []
    for orig_ref in asset_ids:
        if orig_ref.startswith("stock://"):
            sid = orig_ref.replace("stock://", "", 1)
            if sid in stock_ids:
                try:
                    mat = materialize_stock_asset(sid, builtin_cache_dir)
                    if mat.is_file():
                        paths[orig_ref] = str(mat)
                except Exception:
                    pass
            continue
        if orig_ref.startswith("element://"):
            eid = orig_ref.replace("element://", "", 1)
            try:
                mat_png = materialize_element_asset(eid, builtin_cache_dir, fmt="png")
                materialize_element_asset(eid, builtin_cache_dir, fmt="svg")
                if mat_png.is_file():
                    paths[orig_ref] = str(mat_png)
            except Exception:
                pass
            continue
        db_refs.append(orig_ref)

    if not db_refs:
        return paths

    clean_ids = [a.replace("asset://", "") for a in db_refs]
    rows = (
        await db.execute(
            select(MediaAsset).where(
                MediaAsset.workspace_id == workspace_id,
                MediaAsset.id.in_(clean_ids),
            )
        )
    ).scalars().all()
    row_map = {r.id: r for r in rows}
    for orig_ref in db_refs:
        cid = orig_ref.replace("asset://", "")
        asset = row_map.get(cid)
        if asset:
            try:
                safe_file = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
                if os.path.isfile(safe_file):
                    paths[orig_ref] = safe_file
            except ValueError:
                continue
    return paths


def _serialize_scene(doc: SceneDocument) -> Dict[str, Any]:
    return {
        "id": doc.id,
        "workspace_id": doc.workspace_id,
        "project_id": doc.project_id,
        "brand_version_id": doc.brand_version_id,
        "title": doc.title,
        "kind": doc.kind,
        "current_version_no": doc.current_version_no,
        "quality_score": doc.quality_score,
        "scene": json.loads(doc.scene_json),
        "created_at": doc.created_at,
        "updated_at": doc.updated_at,
    }


@router.get("/templates", response_model=APIResponse[List[Dict[str, Any]]], summary="List Reusable Clean-Room Scene Templates")
async def list_scene_templates(user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    return APIResponse(data=get_scene_templates())


@router.get("/palette-harmony", response_model=APIResponse[Dict[str, Any]], summary="Generate Accessible WCAG Color Palette Harmonies")
async def palette_harmony_endpoint(
    base_hex: str = "#7650D7",
    scheme: str = "analogous",
    user: AuthenticatedUser = Depends(get_current_user),
):
    _ = user
    if scheme not in ("complementary", "analogous", "triadic", "monochrome"):
        raise HTTPException(status_code=422, detail="Unsupported palette scheme.")
    return APIResponse(data=generate_wcag_palette(base_hex=base_hex, scheme=scheme))  # type: ignore[arg-type]


class ImportSvgRequest(BaseModel):
    workspace_id: str
    svg_markup: str = Field(..., min_length=10, max_length=2_000_000)
    title: str = "Imported Vector Graphic"
    width: int = Field(default=1080, ge=64, le=4096)
    height: int = Field(default=1080, ge=64, le=4096)
    project_id: Optional[str] = None
    brand_version_id: Optional[str] = None


@router.post("/import-svg", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Safely Import SVG Markup Into Editable SceneGraph")
async def import_svg_scene_endpoint(
    req: ImportSvgRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    try:
        parsed_layers = import_svg_to_layers(req.svg_markup, target_width=req.width, target_height=req.height)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Invalid SVG payload: {exc}") from exc
    if not parsed_layers:
        raise HTTPException(status_code=422, detail="No supported SVG geometry elements found to import.")

    scene_dict = {
        "schemaVersion": "1.0.0",
        "id": f"scn_{uuid.uuid4().hex[:10]}",
        "kind": "graphic",
        "brandVersionId": req.brand_version_id or "bv_default",
        "canvas": {
            "width": req.width,
            "height": req.height,
            "aspectRatio": "16:9" if req.width > req.height else ("1:1" if req.width == req.height else "4:5"),
            "fps": 30,
            "durationMs": 0,
            "background": {"type": "solid", "value": "#101116"},
            "safeZonePreset": "square_clean",
        },
        "layers": parsed_layers,
        "provenance": {"sourceTemplateId": "svg_import", "contentHash": "imported000000"},
    }
    validated = validate_scene_graph(scene_dict).model_dump()
    validated["provenance"]["contentHash"] = compute_scene_hash(validated)
    proj_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)
    scene_id = str(uuid.uuid4())
    doc = SceneDocument(
        id=scene_id,
        workspace_id=req.workspace_id,
        project_id=proj_id,
        brand_version_id=req.brand_version_id,
        title=req.title,
        kind="graphic",
        current_version_no=1,
        scene_json=json.dumps(validated),
        quality_score=90,
        created_by_id=user.user_id,
    )
    db.add(doc)
    db.add(
        SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=scene_id,
            workspace_id=req.workspace_id,
            version_no=1,
            scene_json=doc.scene_json,
            content_hash=validated["provenance"]["contentHash"],
            change_summary=f"Imported SVG ({len(parsed_layers)} layers)",
            created_by_id=user.user_id,
        )
    )
    await db.commit()
    await db.refresh(doc)
    return APIResponse(data=_serialize_scene(doc), message=f"Imported {len(parsed_layers)} editable SVG layers.")


@router.post("/trace-image", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Trace Raster Image Contours Into Editable Vector SceneGraph")
async def trace_raster_scene_endpoint(
    workspace_id: str = Form(...),
    title: str = Form("Traced Vector Artwork"),
    file: Optional[UploadFile] = File(None),
    media_asset_id: Optional[str] = Form(None),
    project_id: Optional[str] = Form(None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    raw_bytes: Optional[bytes] = None
    if file is not None:
        raw_bytes = await file.read()
    elif media_asset_id:
        asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == media_asset_id))).scalar_one_or_none()
        if not asset or asset.workspace_id != workspace_id:
            raise HTTPException(status_code=404, detail="Media asset not found in workspace.")
        safe_p = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
        if os.path.isfile(safe_p):
            with open(safe_p, "rb") as fh:
                raw_bytes = fh.read()
    if not raw_bytes:
        raise HTTPException(status_code=422, detail="Provide an uploaded image file or valid media_asset_id.")

    try:
        traced_layers, src_w, src_h = trace_raster_to_vector_layers(raw_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if not traced_layers:
        raise HTTPException(status_code=422, detail="No distinguishable contours traced from source image.")

    scene_dict = {
        "schemaVersion": "1.0.0",
        "id": f"scn_{uuid.uuid4().hex[:10]}",
        "kind": "graphic",
        "brandVersionId": "bv_default",
        "canvas": {
            "width": 1080,
            "height": 1080,
            "aspectRatio": "1:1",
            "fps": 30,
            "durationMs": 0,
            "background": {"type": "solid", "value": "#101116"},
            "safeZonePreset": "square_clean",
        },
        "layers": traced_layers,
        "provenance": {"sourceTemplateId": "raster_trace", "contentHash": "traced00000000"},
    }
    validated = validate_scene_graph(scene_dict).model_dump()
    validated["provenance"]["contentHash"] = compute_scene_hash(validated)
    proj_id = await resolve_workspace_project_id(workspace_id, project_id, user.user_id, db)
    scene_id = str(uuid.uuid4())
    doc = SceneDocument(
        id=scene_id,
        workspace_id=workspace_id,
        project_id=proj_id,
        brand_version_id=None,
        title=title,
        kind="graphic",
        current_version_no=1,
        scene_json=json.dumps(validated),
        quality_score=90,
        created_by_id=user.user_id,
    )
    db.add(doc)
    db.add(
        SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=scene_id,
            workspace_id=workspace_id,
            version_no=1,
            scene_json=doc.scene_json,
            content_hash=validated["provenance"]["contentHash"],
            change_summary=f"Traced {src_w}x{src_h} raster into {len(traced_layers)} vector layers",
            created_by_id=user.user_id,
        )
    )
    await db.commit()
    await db.refresh(doc)
    return APIResponse(data=_serialize_scene(doc), message=f"Traced raster into {len(traced_layers)} vector path layers.")


@router.get("/", response_model=APIResponse[List[Dict[str, Any]]], summary="List Scenes in Workspace")
async def list_scenes(
    workspace_id: str,
    project_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    conds = [SceneDocument.workspace_id == workspace_id]
    if project_id:
        conds.append(SceneDocument.project_id == project_id)
    rows = (await db.execute(select(SceneDocument).where(*conds).order_by(desc(SceneDocument.updated_at)))).scalars().all()
    return APIResponse(data=[_serialize_scene(r) for r in rows])


@router.post("/", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Create Persistent SceneGraph v1.0")
async def create_scene(
    req: SceneCreateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to create scenes.")

    if req.project_id:
        proj = (await db.execute(select(Project).where(Project.id == req.project_id))).scalar_one_or_none()
        if not proj or proj.workspace_id != req.workspace_id:
            raise HTTPException(status_code=403, detail="Project does not belong to target workspace.")

    brand_dna = await _load_brand_dna(req.brand_version_id, req.workspace_id, db)

    if req.scene is not None:
        raw_scene = copy.deepcopy(req.scene)
    else:
        templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
        base = templates.get(req.template_id or "tpl_product_launch")
        if not base:
            raise HTTPException(status_code=404, detail=f"Template '{req.template_id}' not found.")
        raw_scene = copy.deepcopy(base)

    scene_id = f"scn_{uuid.uuid4().hex[:12]}"
    raw_scene["id"] = scene_id
    if req.brand_version_id:
        raw_scene["brandVersionId"] = req.brand_version_id
    raw_scene.setdefault("provenance", {"sourceTemplateId": req.template_id or "custom", "contentHash": "00000000"})

    try:
        validated = validate_scene_graph(raw_scene)
    except SceneGraphValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    qg = evaluate_scene_quality(validated, brand_dna_input=brand_dna)
    scene_dict = validated.model_dump()
    scene_dict["provenance"]["qualityGateScore"] = qg["score"]
    scene_dict["provenance"]["contentHash"] = compute_scene_hash(scene_dict)

    doc = SceneDocument(
        id=scene_id,
        workspace_id=req.workspace_id,
        project_id=req.project_id,
        brand_version_id=req.brand_version_id,
        title=req.title.strip(),
        kind=scene_dict["kind"],
        current_version_no=1,
        scene_json=json.dumps(scene_dict),
        quality_score=qg["score"],
        created_by_id=user.user_id,
    )
    db.add(doc)
    await db.flush()

    rev = SceneRevision(
        id=str(uuid.uuid4()),
        scene_id=scene_id,
        workspace_id=req.workspace_id,
        version_no=1,
        scene_json=doc.scene_json,
        content_hash=scene_dict["provenance"]["contentHash"],
        change_summary="Initial scene created",
        created_by_id=user.user_id,
    )
    db.add(rev)
    await db.commit()
    await db.refresh(doc)
    data = _serialize_scene(doc)
    data["quality_gate"] = qg
    return APIResponse(data=data, message="Scene created and validated.")


@router.get("/{scene_id}", response_model=APIResponse[Dict[str, Any]], summary="Get SceneDocument with Live QualityGate")
async def get_scene(
    scene_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    await get_user_workspace_role(doc.workspace_id, user, db)
    brand_dna = await _load_brand_dna(doc.brand_version_id, doc.workspace_id, db) if doc.brand_version_id else None
    scene_dict = json.loads(doc.scene_json)
    data = _serialize_scene(doc)
    data["quality_gate"] = evaluate_scene_quality(scene_dict, brand_dna_input=brand_dna)
    return APIResponse(data=data)


@router.put("/{scene_id}", response_model=APIResponse[Dict[str, Any]], summary="Update SceneGraph and Save Revision")
async def update_scene(
    scene_id: str,
    req: SceneUpdateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot edit scenes.")

    target_brand_id = req.brand_version_id if req.brand_version_id is not None else doc.brand_version_id
    brand_dna = await _load_brand_dna(target_brand_id, doc.workspace_id, db) if target_brand_id else None

    raw_scene = copy.deepcopy(req.scene)
    raw_scene["id"] = doc.id
    if target_brand_id:
        raw_scene["brandVersionId"] = target_brand_id
    try:
        validated = validate_scene_graph(raw_scene)
    except SceneGraphValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    qg = evaluate_scene_quality(validated, brand_dna_input=brand_dna)
    scene_dict = validated.model_dump()
    scene_dict["provenance"]["qualityGateScore"] = qg["score"]
    scene_dict["provenance"]["contentHash"] = compute_scene_hash(scene_dict)

    next_ver = doc.current_version_no + 1
    if req.title:
        doc.title = req.title.strip()
    doc.brand_version_id = target_brand_id
    doc.current_version_no = next_ver
    doc.scene_json = json.dumps(scene_dict)
    doc.quality_score = qg["score"]

    rev = SceneRevision(
        id=str(uuid.uuid4()),
        scene_id=doc.id,
        workspace_id=doc.workspace_id,
        version_no=next_ver,
        scene_json=doc.scene_json,
        content_hash=scene_dict["provenance"]["contentHash"],
        change_summary=req.change_summary[:250],
        created_by_id=user.user_id,
    )
    db.add(rev)
    await db.commit()
    await db.refresh(doc)
    data = _serialize_scene(doc)
    data["quality_gate"] = qg
    return APIResponse(data=data, message=f"Saved revision v{next_ver}.")


@router.get("/{scene_id}/revisions", response_model=APIResponse[List[Dict[str, Any]]], summary="List Saved Scene Revisions")
async def list_scene_revisions(
    scene_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    await get_user_workspace_role(doc.workspace_id, user, db)
    revs = (
        await db.execute(
            select(SceneRevision)
            .where(SceneRevision.scene_id == scene_id)
            .order_by(desc(SceneRevision.version_no))
        )
    ).scalars().all()
    return APIResponse(
        data=[
            {
                "id": r.id,
                "version_no": r.version_no,
                "content_hash": r.content_hash,
                "change_summary": r.change_summary,
                "created_at": r.created_at,
            }
            for r in revs
        ]
    )


@router.post("/{scene_id}/restore/{version_no}", response_model=APIResponse[Dict[str, Any]], summary="Restore Earlier Scene Revision")
async def restore_scene_revision(
    scene_id: str,
    version_no: int,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    target_rev = (
        await db.execute(
            select(SceneRevision).where(
                SceneRevision.scene_id == scene_id,
                SceneRevision.version_no == version_no,
            )
        )
    ).scalar_one_or_none()
    if not target_rev:
        raise HTTPException(status_code=404, detail=f"Revision v{version_no} not found.")

    brand_dna = await _load_brand_dna(doc.brand_version_id, doc.workspace_id, db) if doc.brand_version_id else None
    restored_dict = json.loads(target_rev.scene_json)
    qg = evaluate_scene_quality(restored_dict, brand_dna_input=brand_dna)

    next_ver = doc.current_version_no + 1
    doc.current_version_no = next_ver
    doc.scene_json = json.dumps(restored_dict)
    doc.quality_score = qg["score"]
    db.add(
        SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=doc.id,
            workspace_id=doc.workspace_id,
            version_no=next_ver,
            scene_json=doc.scene_json,
            content_hash=compute_scene_hash(restored_dict),
            change_summary=f"Restored from v{version_no}",
            created_by_id=user.user_id,
        )
    )
    await db.commit()
    await db.refresh(doc)
    data = _serialize_scene(doc)
    data["quality_gate"] = qg
    return APIResponse(data=data, message=f"Restored v{version_no} as revision v{next_ver}.")


@router.post("/{scene_id}/reflow", response_model=APIResponse[Dict[str, Any]], summary="Execute Deterministic Cross-Format Reflow")
async def reflow_scene_endpoint(
    scene_id: str,
    req: SceneReflowRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if req.persist and role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    brand_dna = await _load_brand_dna(doc.brand_version_id, doc.workspace_id, db) if doc.brand_version_id else None
    current_scene = json.loads(doc.scene_json)
    try:
        reflowed = reflow_scene_graph(
            current_scene,
            target_aspect=req.target_aspect,
            target_safe_zone=req.target_safe_zone,
            brand_dna_input=brand_dna,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    qg = evaluate_scene_quality(reflowed, brand_dna_input=brand_dna)
    reflowed["provenance"]["qualityGateScore"] = qg["score"]

    if req.persist:
        next_ver = doc.current_version_no + 1
        doc.current_version_no = next_ver
        doc.scene_json = json.dumps(reflowed)
        doc.quality_score = qg["score"]
        db.add(
            SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=doc.id,
                workspace_id=doc.workspace_id,
                version_no=next_ver,
                scene_json=doc.scene_json,
                content_hash=reflowed["provenance"]["contentHash"],
                change_summary=f"Reflowed to {req.target_aspect}",
                created_by_id=user.user_id,
            )
        )
        await db.commit()
        await db.refresh(doc)

    data = _serialize_scene(doc) if req.persist else {"id": doc.id, "scene": reflowed}
    data["quality_gate"] = qg
    return APIResponse(data=data, message=f"Reflowed cleanly to {req.target_aspect}.")


@router.post("/{scene_id}/export", response_model=APIResponse[Dict[str, Any]], summary="Render SceneGraph to PNG, JPEG, SVG, PDF, or ZIP Package")
async def export_scene_artifacts(
    scene_id: str,
    req: SceneExportRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot export render artifacts.")

    allowed_formats = {"png", "jpeg", "jpg", "svg", "pdf", "pptx", "zip"}
    normalized_formats = []
    for f in req.formats:
        fl = f.lower().strip()
        if fl not in allowed_formats:
            raise HTTPException(status_code=422, detail=f"Unsupported scene export format '{f}'.")
        normalized_formats.append("jpeg" if fl == "jpg" else fl)

    if req.include_zip and "zip" not in normalized_formats:
        normalized_formats.append("zip")

    brand_dna = await _load_brand_dna(doc.brand_version_id, doc.workspace_id, db) if doc.brand_version_id else None
    scene_dict = json.loads(doc.scene_json)
    asset_paths = await _resolve_scene_asset_paths(scene_dict, doc.workspace_id, db)
    qg = evaluate_scene_quality(scene_dict, brand_dna_input=brand_dna)

    render_batch_id = uuid.uuid4().hex[:8]
    out_dir = resolve_safe_storage_path(
        settings.STORAGE_EXPORTS,
        os.path.join(doc.workspace_id, f"scene_{doc.id}_{render_batch_id}"),
    )
    os.makedirs(out_dir, exist_ok=True)
    export_project_id = await resolve_workspace_project_id(doc.workspace_id, doc.project_id, user.user_id, db)

    outputs: List[Dict[str, Any]] = []
    generated_files: Dict[str, str] = {}

    render_targets = [f for f in normalized_formats if f != "zip"]
    if "zip" in normalized_formats and not render_targets:
        render_targets = ["png", "svg", "pdf"]

    for fmt in dict.fromkeys(render_targets):
        ext = "jpg" if fmt == "jpeg" else fmt
        fname = f"{doc.id}_v{doc.current_version_no}_{render_batch_id}.{ext}"
        fpath = resolve_safe_storage_path(out_dir, fname)

        if fmt == "svg":
            meta = await asyncio.to_thread(render_scene_to_svg, scene_dict, fpath, brand_dna_input=brand_dna, asset_paths=asset_paths, page_index=req.page_index)
        elif fmt in ("png", "jpeg"):
            meta = await asyncio.to_thread(render_scene_raster, scene_dict, fpath, image_format=fmt, brand_dna_input=brand_dna, asset_paths=asset_paths, page_index=req.page_index)
        elif fmt == "pdf":
            meta = await asyncio.to_thread(render_scene_to_pdf, scene_dict, fpath, brand_dna_input=brand_dna, asset_paths=asset_paths)
        elif fmt == "pptx":
            meta = await asyncio.to_thread(export_scene_to_pptx, scene_dict, fpath, brand_dna_input=brand_dna, asset_paths=asset_paths)
        else:
            continue

        generated_files[f"scene.{ext}"] = fpath
        exp_id = str(uuid.uuid4())
        db.add(
            Export(
                id=exp_id,
                workspace_id=doc.workspace_id,
                project_id=export_project_id,
                file_name=fname,
                file_path=fpath.replace("\\", "/"),
                file_size_bytes=meta["file_size_bytes"],
                target_platform=scene_dict["canvas"]["aspectRatio"],
                download_url=f"/api/v1/scenes/exports/{exp_id}/download",
            )
        )
        outputs.append(
            {
                "export_id": exp_id,
                "format": fmt,
                "file_name": fname,
                "file_size_bytes": meta["file_size_bytes"],
                "sha256": meta["sha256"],
                "download_url": f"/api/v1/scenes/exports/{exp_id}/download",
            }
        )

    if "zip" in normalized_formats:
        zip_name = f"{doc.id}_v{doc.current_version_no}_{render_batch_id}.zip"
        zip_path = resolve_safe_storage_path(out_dir, zip_name)
        zip_meta = await asyncio.to_thread(
            build_creative_zip_package,
            output_path=zip_path,
            files=generated_files,
            manifest={
                "sceneId": doc.id,
                "versionNo": doc.current_version_no,
                "brandVersionId": doc.brand_version_id,
                "qualityGate": qg,
                "sceneGraph": scene_dict,
            },
        )
        zip_id = str(uuid.uuid4())
        db.add(
            Export(
                id=zip_id,
                workspace_id=doc.workspace_id,
                project_id=export_project_id,
                file_name=zip_name,
                file_path=zip_path.replace("\\", "/"),
                file_size_bytes=zip_meta["file_size_bytes"],
                target_platform="creative_package",
                download_url=f"/api/v1/scenes/exports/{zip_id}/download",
            )
        )
        outputs.append(
            {
                "export_id": zip_id,
                "format": "zip",
                "file_name": zip_name,
                "file_size_bytes": zip_meta["file_size_bytes"],
                "sha256": zip_meta["sha256"],
                "download_url": f"/api/v1/scenes/exports/{zip_id}/download",
            }
        )

    await db.commit()
    return APIResponse(
        data={
            "scene_id": doc.id,
            "quality_gate": qg,
            "artifacts": outputs,
        },
        message="Rendered and verified creative export artifacts.",
    )


@router.get("/exports/{export_id}/download", summary="Download Verified Creative Artifact")
async def download_scene_export(
    export_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    exp = (await db.execute(select(Export).where(Export.id == export_id))).scalar_one_or_none()
    if not exp:
        raise HTTPException(status_code=404, detail="Export record not found.")
    await get_user_workspace_role(exp.workspace_id, user, db)

    try:
        safe_path = resolve_safe_storage_path(settings.STORAGE_EXPORTS, exp.file_path)
    except ValueError:
        raise HTTPException(status_code=403, detail="Unauthorized export path.")
    if not os.path.isfile(safe_path):
        raise HTTPException(status_code=404, detail="Export file missing from disk.")
    headers = {"X-Content-Type-Options": "nosniff"}
    if safe_path.lower().endswith(".svg"):
        headers["Content-Security-Policy"] = "default-src 'none'; sandbox; style-src 'unsafe-inline'"
    return FileResponse(safe_path, filename=exp.file_name, headers=headers)


class SceneOpRequest(BaseModel):
    op: str  # group | ungroup | align | add_page | update_page | delete_page | reorder_pages | reorder_z | boolean_op | recolor
    layer_ids: List[str] = Field(default_factory=list)
    group_id: Optional[str] = None
    align_mode: str = "center"
    direction: str = "front"  # front | back | forward | backward
    boolean_mode: str = "union"  # union | subtract | intersect | exclude
    page_id: Optional[str] = None
    page_ids: List[str] = Field(default_factory=list)
    page_name: str = "New Page"
    page_notes: Optional[str] = None
    page_layers: Optional[List[Dict[str, Any]]] = None
    sync_primary: bool = False
    copy_active_layers: bool = True
    color_map: Dict[str, str] = Field(default_factory=dict)
    persist: bool = True


@router.post("/{scene_id}/duplicate", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Duplicate Scene Document")
async def duplicate_scene_endpoint(
    scene_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    new_id = str(uuid.uuid4())
    cloned = duplicate_scene(json.loads(doc.scene_json), new_id=new_id)
    copy_doc = SceneDocument(
        id=new_id,
        workspace_id=doc.workspace_id,
        project_id=doc.project_id,
        brand_version_id=doc.brand_version_id,
        title=f"{doc.title} (Copy)",
        kind=doc.kind,
        current_version_no=1,
        scene_json=json.dumps(cloned),
        quality_score=doc.quality_score,
        created_by_id=user.user_id,
    )
    db.add(copy_doc)
    db.add(
        SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=new_id,
            workspace_id=doc.workspace_id,
            version_no=1,
            scene_json=json.dumps(cloned),
            content_hash=cloned["provenance"]["contentHash"],
            change_summary=f"Duplicated from {doc.id[:8]}",
            created_by_id=user.user_id,
        )
    )
    await db.commit()
    await db.refresh(copy_doc)
    return APIResponse(data=_serialize_scene(copy_doc), message="Scene duplicated cleanly.")


@router.post("/{scene_id}/fix-quality", response_model=APIResponse[Dict[str, Any]], summary="Deterministically Repair BrandDNA & Layout Violations")
async def fix_scene_quality_endpoint(
    scene_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    brand_dna = await _load_brand_dna(doc.brand_version_id, doc.workspace_id, db)
    res = apply_quality_auto_fixes(json.loads(doc.scene_json), brand_dna_input=brand_dna)

    doc.current_version_no += 1
    doc.scene_json = json.dumps(res["scene"])
    doc.quality_score = res["after"]["score"]
    db.add(
        SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=doc.id,
            workspace_id=doc.workspace_id,
            version_no=doc.current_version_no,
            scene_json=doc.scene_json,
            content_hash=res["scene"]["provenance"]["contentHash"],
            change_summary="; ".join(res["fixes_applied"])[:250],
            created_by_id=user.user_id,
        )
    )
    await db.commit()
    await db.refresh(doc)
    return APIResponse(
        data={
            "scene": _serialize_scene(doc),
            "before": res["before"],
            "after": res["after"],
            "fixes_applied": res["fixes_applied"],
        },
        message=f"Auto-fixed QualityGate ({res['before']['score']} -> {res['after']['score']}).",
    )


@router.post("/{scene_id}/ops", response_model=APIResponse[Dict[str, Any]], summary="Apply SceneGraph Layer Operation (Group/Ungroup/Align/Page)")
async def scene_layer_ops_endpoint(
    scene_id: str,
    req: SceneOpRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    cur_scene = json.loads(doc.scene_json)
    try:
        if req.op == "group":
            updated = group_layers(cur_scene, req.layer_ids)
        elif req.op == "ungroup":
            updated = ungroup_layer(cur_scene, req.group_id or "")
        elif req.op == "align":
            updated = align_layers(cur_scene, req.layer_ids, req.align_mode)  # type: ignore[arg-type]
        elif req.op == "add_page":
            updated = add_scene_page(cur_scene, req.page_name, copy_active_layers=req.copy_active_layers)
        elif req.op == "update_page":
            updated = update_scene_page(
                cur_scene,
                req.page_id or "",
                name=req.page_name if req.page_name != "New Page" else None,
                notes=req.page_notes,
                layers=req.page_layers,
                sync_primary=req.sync_primary,
            )
        elif req.op == "delete_page":
            updated = delete_scene_page(cur_scene, req.page_id or "")
        elif req.op == "reorder_pages":
            updated = reorder_scene_pages(cur_scene, req.page_ids)
        elif req.op == "reorder_z":
            lid = req.layer_ids[0] if req.layer_ids else (req.group_id or "")
            updated = reorder_layer_z(cur_scene, lid, req.direction)  # type: ignore[arg-type]
        elif req.op == "boolean_op":
            updated = apply_boolean_op_to_scene(cur_scene, req.layer_ids, req.boolean_mode)  # type: ignore[arg-type]
        elif req.op == "recolor":
            updated = recolor_scene_layers(cur_scene, req.color_map)
        else:
            raise ValueError(f"Unsupported scene op '{req.op}'")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    brand_dna = await _load_brand_dna(doc.brand_version_id, doc.workspace_id, db)
    qg = evaluate_scene_quality(updated, brand_dna_input=brand_dna)
    updated["provenance"]["qualityGateScore"] = qg["score"]

    if req.persist:
        doc.current_version_no += 1
        doc.scene_json = json.dumps(updated)
        doc.quality_score = qg["score"]
        db.add(
            SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=doc.id,
                workspace_id=doc.workspace_id,
                version_no=doc.current_version_no,
                scene_json=doc.scene_json,
                content_hash=updated["provenance"]["contentHash"],
                change_summary=f"Scene operation: {req.op}",
                created_by_id=user.user_id,
            )
        )
        await db.commit()
        await db.refresh(doc)
        return APIResponse(data={"scene": _serialize_scene(doc), "quality_gate": qg})
    return APIResponse(data={"scene": {"scene": updated}, "quality_gate": qg})


@router.get("/animations/presets", response_model=APIResponse[List[Dict[str, Any]]], summary="List Built-In SceneGraph 2D Animation Presets")
async def list_animation_presets(user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    from engines.rendering.animation_exporter import ANIMATION_PRESETS
    return APIResponse(data=list(ANIMATION_PRESETS.values()))


class AnimatePresetRequest(BaseModel):
    preset_id: str = "hero_entrance"
    duration_ms: int = Field(default=2000, ge=500, le=10000)


class AnimateExportRequest(BaseModel):
    duration_ms: int = Field(default=2000, ge=500, le=10000)
    fps: int = Field(default=15, ge=8, le=30)
    format: str = "webm"


@router.post("/{scene_id}/animate-preset", response_model=APIResponse[Dict[str, Any]], summary="Apply 2D Motion Preset to SceneGraph")
async def apply_scene_animation_preset(
    scene_id: str,
    req: AnimatePresetRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from engines.rendering.animation_exporter import build_animations_for_scene

    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    scene_dict = json.loads(doc.scene_json)
    try:
        tracks = build_animations_for_scene(scene_dict, req.preset_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    scene_dict["animations"] = tracks
    scene_dict["canvas"]["durationMs"] = req.duration_ms
    validated = validate_scene_graph(scene_dict).model_dump()
    validated["provenance"]["contentHash"] = compute_scene_hash(validated)

    doc.current_version_no += 1
    doc.scene_json = json.dumps(validated)
    db.add(
        SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=doc.id,
            workspace_id=doc.workspace_id,
            version_no=doc.current_version_no,
            scene_json=doc.scene_json,
            content_hash=validated["provenance"]["contentHash"],
            change_summary=f"Applied animation preset: {req.preset_id}",
            created_by_id=user.user_id,
        )
    )
    await db.commit()
    await db.refresh(doc)
    return APIResponse(data=_serialize_scene(doc), message=f"Animation preset '{req.preset_id}' applied ({len(tracks)} track(s)).")


@router.post("/{scene_id}/animate-export", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Render Animated SceneGraph to Playable WebM Video")
async def export_animated_scene_endpoint(
    scene_id: str,
    req: AnimateExportRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.models.business import UsageEvent
    from app.models.projects import MediaAsset
    from engines.rendering.animation_exporter import export_animated_scene

    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    scene_dict = json.loads(doc.scene_json)
    brand_dna = await _load_brand_dna(doc.brand_version_id, doc.workspace_id, db) if doc.brand_version_id else None

    asset_paths = await _resolve_scene_asset_paths(scene_dict, doc.workspace_id, db)

    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, doc.workspace_id)
    os.makedirs(out_dir, exist_ok=True)
    exp_id = str(uuid.uuid4())
    file_name = f"anim_{doc.id[:8]}_{exp_id[:6]}.webm"
    out_path = resolve_safe_storage_path(out_dir, file_name)

    res = await export_animated_scene(
        scene_input=scene_dict,
        output_path=out_path,
        brand_dna_input=brand_dna,
        asset_paths=asset_paths,
        duration_ms=req.duration_ms,
        fps=req.fps,
    )
    from app.core.dependencies import resolve_workspace_project_id
    resolved_proj_id = await resolve_workspace_project_id(doc.workspace_id, doc.project_id, user.user_id, db)
    db.add(
        Export(
            id=exp_id,
            workspace_id=doc.workspace_id,
            project_id=resolved_proj_id,
            file_name=file_name,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=res["file_size_bytes"],
            target_platform="animation_studio",
            download_url=f"/api/v1/scenes/exports/{exp_id}/download",
        )
    )
    db.add(UsageEvent(id=str(uuid.uuid4()), workspace_id=doc.workspace_id, event_type="animation_export", quantity=1.0, unit="webm"))
    await db.commit()
    return APIResponse(
        data={**res, "export_id": exp_id, "file_name": file_name, "download_url": f"/api/v1/scenes/exports/{exp_id}/download"},
        message=f"Rendered animated WebM ({res['frame_count']} frames @ {res['fps']} fps).",
    )


@router.delete("/{scene_id}", response_model=APIResponse[Dict[str, str]], summary="Delete SceneDocument")
async def delete_scene(
    scene_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = (await db.execute(select(SceneDocument).where(SceneDocument.id == scene_id))).scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Scene not found.")
    role = await get_user_workspace_role(doc.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    await db.delete(doc)
    await db.commit()
    return APIResponse(data={"deleted_id": scene_id}, message="Scene deleted cleanly.")
