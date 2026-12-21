"""
Creator Engine — Batch Creative Automation Endpoints (`/api/v1/batch`)
"""

import html
import json
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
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
from app.models.creative import BatchItem, BatchJob, BrandDNAVersion
from app.models.editing import Export
from app.models.projects import Project
from app.schemas.common import APIResponse
from engines.campaign.batch_engine import execute_batch_generation, parse_batch_csv
from engines.rendering.creative_renderer import build_creative_zip_package

router = APIRouter()


class BatchExecuteRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    brand_version_id: Optional[str] = None
    name: str = Field(..., min_length=2, max_length=255)
    template_id: str = "tpl_product_launch"
    aspect_ratio: str = "1:1"
    csv_text: Optional[str] = None
    rows: Optional[List[Dict[str, Any]]] = None
    naming_pattern: str = "{batch}_{index}_{slug}_{aspect}"


class BatchItemRetryRequest(BaseModel):
    override_vars: Optional[Dict[str, Any]] = None


def _serialize_item(item: BatchItem) -> Dict[str, Any]:
    return {
        "id": item.id,
        "batch_job_id": item.batch_job_id,
        "row_index": item.row_index,
        "slug": item.slug,
        "aspect_ratio": item.aspect_ratio,
        "input_vars": json.loads(item.input_json or "{}"),
        "status": item.status,
        "quality_score": item.quality_score,
        "blocking_violations": item.blocking_violations,
        "svg_export_id": item.svg_export_id,
        "png_export_id": item.png_export_id,
        "png_download_url": f"/api/v1/scenes/exports/{item.png_export_id}/download" if item.png_export_id else None,
        "svg_download_url": f"/api/v1/scenes/exports/{item.svg_export_id}/download" if item.svg_export_id else None,
        "error_message": item.error_message,
    }


def _serialize_batch(job: BatchJob, items: List[BatchItem]) -> Dict[str, Any]:
    return {
        "id": job.id,
        "workspace_id": job.workspace_id,
        "project_id": job.project_id,
        "brand_version_id": job.brand_version_id,
        "name": job.name,
        "template_id": job.template_id,
        "aspect_ratio": job.aspect_ratio,
        "status": job.status,
        "total_items": job.total_items,
        "succeeded_items": job.succeeded_items,
        "failed_items": job.failed_items,
        "zip_export_id": job.zip_export_id,
        "zip_download_url": f"/api/v1/scenes/exports/{job.zip_export_id}/download" if job.zip_export_id else None,
        "items": [_serialize_item(i) for i in items],
        "created_at": job.created_at,
    }


@router.get("/", response_model=APIResponse[List[Dict[str, Any]]], summary="List Workspace Batch Automation Jobs")
async def list_batch_jobs(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    jobs = (
        await db.execute(select(BatchJob).where(BatchJob.workspace_id == workspace_id).order_by(desc(BatchJob.created_at)))
    ).scalars().all()
    if not jobs:
        return APIResponse(data=[])
    job_ids = [j.id for j in jobs]
    items = (
        await db.execute(select(BatchItem).where(BatchItem.batch_job_id.in_(job_ids)).order_by(BatchItem.row_index))
    ).scalars().all()
    by_job: Dict[str, List[BatchItem]] = {jid: [] for jid in job_ids}
    for it in items:
        by_job.setdefault(it.batch_job_id, []).append(it)
    return APIResponse(data=[_serialize_batch(j, by_job.get(j.id, [])) for j in jobs])


@router.get("/{batch_id}", response_model=APIResponse[Dict[str, Any]], summary="Inspect Batch Automation Job Details")
async def get_batch_job(
    batch_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    job = (await db.execute(select(BatchJob).where(BatchJob.id == batch_id))).scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Batch job not found.")
    await get_user_workspace_role(job.workspace_id, user, db)
    items = (
        await db.execute(select(BatchItem).where(BatchItem.batch_job_id == job.id).order_by(BatchItem.row_index))
    ).scalars().all()
    return APIResponse(data=_serialize_batch(job, list(items)))


@router.post("/execute", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Execute CSV/JSON Batch Creative Generation")
async def execute_batch(
    req: BatchExecuteRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot execute batch jobs.")

    resolved_project_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)

    try:
        rows = req.rows if req.rows is not None else parse_batch_csv(req.csv_text or "")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    brand_dna = None
    if req.brand_version_id:
        bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == req.brand_version_id))).scalar_one_or_none()
        if not bv or bv.workspace_id != req.workspace_id:
            raise HTTPException(status_code=404, detail="Referenced BrandDNA version not found in workspace.")
        brand_dna = json.loads(bv.dna_json)

    batch_id = str(uuid.uuid4())
    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(req.workspace_id, "batch", batch_id))

    try:
        result = execute_batch_generation(
            batch_name=req.name,
            rows=rows,
            output_dir=out_dir,
            template_id=req.template_id,
            aspect_ratio=req.aspect_ratio,
            brand_dna_input=brand_dna,
            naming_pattern=req.naming_pattern,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    zip_export_id: Optional[str] = None
    zip_info = result.get("zip_package")
    if zip_info and os.path.isfile(zip_info["file_path"]):
        zip_export_id = str(uuid.uuid4())
        db.add(
            Export(
                id=zip_export_id,
                workspace_id=req.workspace_id,
                project_id=resolved_project_id,
                file_name=os.path.basename(zip_info["file_path"]),
                file_path=zip_info["file_path"].replace("\\", "/"),
                file_size_bytes=zip_info["file_size_bytes"],
                target_platform="batch_package",
                download_url=f"/api/v1/scenes/exports/{zip_export_id}/download",
            )
        )
        await db.flush()

    job = BatchJob(
        id=batch_id,
        workspace_id=req.workspace_id,
        project_id=resolved_project_id,
        brand_version_id=req.brand_version_id,
        name=req.name,
        template_id=req.template_id,
        aspect_ratio=req.aspect_ratio,
        status=result["status"],
        total_items=result["total_items"],
        succeeded_items=result["succeeded_items"],
        failed_items=result["failed_items"],
        zip_export_id=zip_export_id,
        created_by_id=user.user_id,
    )
    db.add(job)
    await db.flush()

    saved_items: List[BatchItem] = []
    for it in result["items"]:
        svg_id: Optional[str] = None
        png_id: Optional[str] = None
        if it["status"] == "completed":
            if it.get("svg_file"):
                svg_id = str(uuid.uuid4())
                svg_p = resolve_safe_storage_path(out_dir, it["svg_file"])
                db.add(
                    Export(
                        id=svg_id,
                        workspace_id=req.workspace_id,
                        project_id=resolved_project_id,
                        file_name=it["svg_file"],
                        file_path=svg_p.replace("\\", "/"),
                        file_size_bytes=int(it.get("svg_size_bytes") or os.path.getsize(svg_p)),
                        target_platform=it["aspect_ratio"],
                        download_url=f"/api/v1/scenes/exports/{svg_id}/download",
                    )
                )
            if it.get("png_file"):
                png_id = str(uuid.uuid4())
                png_p = resolve_safe_storage_path(out_dir, it["png_file"])
                db.add(
                    Export(
                        id=png_id,
                        workspace_id=req.workspace_id,
                        project_id=resolved_project_id,
                        file_name=it["png_file"],
                        file_path=png_p.replace("\\", "/"),
                        file_size_bytes=int(it.get("png_size_bytes") or os.path.getsize(png_p)),
                        target_platform=it["aspect_ratio"],
                        download_url=f"/api/v1/scenes/exports/{png_id}/download",
                    )
                )
            await db.flush()

        bi = BatchItem(
            id=str(uuid.uuid4()),
            batch_job_id=batch_id,
            workspace_id=req.workspace_id,
            row_index=it["row_index"],
            slug=it["slug"],
            aspect_ratio=it["aspect_ratio"],
            input_json=json.dumps(it.get("input_vars") or {}),
            status=it["status"],
            quality_score=it.get("quality_score"),
            blocking_violations=it.get("blocking_violations"),
            svg_export_id=svg_id,
            png_export_id=png_id,
            error_message=it.get("error"),
        )
        db.add(bi)
        saved_items.append(bi)

    await db.commit()
    await db.refresh(job)
    return APIResponse(data=_serialize_batch(job, saved_items), message=f"Batch completed: {job.succeeded_items}/{job.total_items} succeeded.")


@router.post("/{batch_id}/items/{item_id}/retry", response_model=APIResponse[Dict[str, Any]], summary="Retry Single Failed Batch Item")
async def retry_batch_item(
    batch_id: str,
    item_id: str,
    req: BatchItemRetryRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    job = (await db.execute(select(BatchJob).where(BatchJob.id == batch_id))).scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Batch job not found.")
    role = await get_user_workspace_role(job.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    item = (await db.execute(select(BatchItem).where(BatchItem.id == item_id, BatchItem.batch_job_id == batch_id))).scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Batch item not found.")

    brand_dna = None
    if job.brand_version_id:
        bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == job.brand_version_id))).scalar_one_or_none()
        if bv:
            brand_dna = json.loads(bv.dna_json)

    vars_dict = json.loads(item.input_json or "{}")
    vars_dict.pop("force_fail", None)
    if req.override_vars:
        vars_dict.update(req.override_vars)

    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(job.workspace_id, "batch", job.id))
    single_res = execute_batch_generation(
        batch_name=job.name,
        rows=[vars_dict],
        output_dir=out_dir,
        template_id=job.template_id,
        aspect_ratio=item.aspect_ratio,
        brand_dna_input=brand_dna,
        naming_pattern="{batch}_retry_{index}_{slug}_{aspect}",
    )
    res_item = single_res["items"][0]
    item.input_json = json.dumps(vars_dict)
    item.status = res_item["status"]
    item.quality_score = res_item.get("quality_score")
    item.blocking_violations = res_item.get("blocking_violations")
    item.error_message = res_item.get("error")

    if res_item["status"] == "completed":
        svg_id = str(uuid.uuid4())
        png_id = str(uuid.uuid4())
        svg_p = resolve_safe_storage_path(out_dir, res_item["svg_file"])
        png_p = resolve_safe_storage_path(out_dir, res_item["png_file"])
        db.add(Export(id=svg_id, workspace_id=job.workspace_id, project_id=job.project_id, file_name=res_item["svg_file"], file_path=svg_p.replace("\\", "/"), file_size_bytes=os.path.getsize(svg_p), target_platform=item.aspect_ratio, download_url=f"/api/v1/scenes/exports/{svg_id}/download"))
        db.add(Export(id=png_id, workspace_id=job.workspace_id, project_id=job.project_id, file_name=res_item["png_file"], file_path=png_p.replace("\\", "/"), file_size_bytes=os.path.getsize(png_p), target_platform=item.aspect_ratio, download_url=f"/api/v1/scenes/exports/{png_id}/download"))
        await db.flush()
        item.svg_export_id = svg_id
        item.png_export_id = png_id

    all_items = (await db.execute(select(BatchItem).where(BatchItem.batch_job_id == job.id).order_by(BatchItem.row_index))).scalars().all()
    job.succeeded_items = sum(1 for x in all_items if x.status == "completed")
    job.failed_items = sum(1 for x in all_items if x.status == "failed")
    job.status = "completed" if job.failed_items == 0 else ("partial" if job.succeeded_items > 0 else "failed")

    # Rebuild aggregate ZIP over all completed exports
    export_ids = [x.png_export_id for x in all_items if x.png_export_id] + [x.svg_export_id for x in all_items if x.svg_export_id]
    if export_ids:
        exps = (await db.execute(select(Export).where(Export.id.in_(export_ids)))).scalars().all()
        zip_files = {e.file_name: resolve_safe_storage_path(settings.STORAGE_EXPORTS, e.file_path) for e in exps if os.path.isfile(resolve_safe_storage_path(settings.STORAGE_EXPORTS, e.file_path))}
        if zip_files:
            zip_path = resolve_safe_storage_path(out_dir, f"batch_{job.id[:8]}_updated.zip")
            zip_info = build_creative_zip_package(zip_path, zip_files, manifest={"batch_id": job.id, "succeeded": job.succeeded_items, "total": job.total_items})
            new_zip_id = str(uuid.uuid4())
            db.add(Export(id=new_zip_id, workspace_id=job.workspace_id, project_id=job.project_id, file_name=os.path.basename(zip_path), file_path=zip_path.replace("\\", "/"), file_size_bytes=zip_info["file_size_bytes"], target_platform="batch_package", download_url=f"/api/v1/scenes/exports/{new_zip_id}/download"))
            await db.flush()
            job.zip_export_id = new_zip_id

    await db.commit()
    await db.refresh(job)
    return APIResponse(data=_serialize_batch(job, list(all_items)), message=f"Retried item #{item.row_index}: {item.status}.")


class BatchCsvPreviewRequest(BaseModel):
    csv_text: str
    naming_pattern: str = "{batch}_{index}_{slug}_{aspect}"


@router.post("/preview-csv", response_model=APIResponse[Dict[str, Any]], summary="Preview, Validate & Deduplicate CSV Batch Rows")
async def preview_batch_csv(req: BatchCsvPreviewRequest):
    parsed = parse_batch_csv(req.csv_text)
    seen_slugs: Dict[str, int] = {}
    errors: List[str] = []
    preview_rows: List[Dict[str, Any]] = []
    for idx, row in enumerate(parsed, start=1):
        raw_slug = str(row.get("slug") or f"row_{idx}").strip()
        count = seen_slugs.get(raw_slug, 0) + 1
        seen_slugs[raw_slug] = count
        dedup_slug = raw_slug if count == 1 else f"{raw_slug}_{count}"
        escaped = {k: html.escape(str(v), quote=True) for k, v in row.items()}
        aspect = str(row.get("aspect_ratio") or "1:1")
        if not str(row.get("headline") or "").strip():
            errors.append(f"Row {idx} ({dedup_slug}): missing required 'headline' column.")
        out_name = (
            req.naming_pattern.replace("{batch}", "batch")
            .replace("{index}", str(idx))
            .replace("{slug}", dedup_slug)
            .replace("{aspect}", aspect.replace(":", "x"))
        )
        preview_rows.append(
            {
                "row_index": idx,
                "slug": dedup_slug,
                "aspect_ratio": aspect,
                "output_name": out_name,
                "escaped_vars": escaped,
            }
        )
    return APIResponse(
        data={
            "valid": len(errors) == 0 and len(preview_rows) > 0,
            "total_rows": len(preview_rows),
            "errors": errors,
            "preview_rows": preview_rows,
            "concurrency_limit": 2,
            "memory_budget_mb": 512,
        }
    )


@router.post("/{batch_id}/cancel", response_model=APIResponse[Dict[str, Any]], summary="Cancel Batch Automation Job")
async def cancel_batch_job(
    batch_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    job = (await db.execute(select(BatchJob).where(BatchJob.id == batch_id))).scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Batch job not found.")
    role = await get_user_workspace_role(job.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    job.status = "cancelled"
    items = (await db.execute(select(BatchItem).where(BatchItem.batch_job_id == job.id).order_by(BatchItem.row_index))).scalars().all()
    for it in items:
        if it.status in ("pending", "running"):
            it.status = "cancelled"
    await db.commit()
    await db.refresh(job)
    return APIResponse(data=_serialize_batch(job, list(items)), message="Batch job cancelled.")
