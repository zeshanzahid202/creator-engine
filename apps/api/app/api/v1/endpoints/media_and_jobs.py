import os
import re
import json
import uuid
import asyncio
from typing import List, Optional, Generator
from datetime import datetime, timezone
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    Query,
    UploadFile,
    File,
    Form,
    Request,
    Response
)
from fastapi.responses import StreamingResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc, func

from app.core.database import get_db
from app.core.dependencies import get_current_user, AuthenticatedUser, get_user_workspace_role
from app.models.projects import MediaAsset, MediaFolder, Project
from app.models.ai import ProcessingJob, Clip
from app.models.editing import Export
from app.models.business import UsageEvent, Notification
from app.schemas.media_and_jobs import (
    MediaAssetCreate,
    MediaAssetResponse,
    MediaFolderCreate,
    MediaFolderResponse,
    TrimRequest,
    ReframeRequest,
    ExportRequest,
    ExportResponse,
    JobCreate,
    JobResponse,
    ClipResponse,
    UsageSummaryResponse,
    NotificationResponse
)
from app.schemas.common import APIResponse
from apps.worker.jobs.job_types import JobType, JobStatus
from apps.worker.services.worker_service import worker_service
from engines.rendering.validation.validator import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES

media_router = APIRouter()
jobs_router = APIRouter()
clips_router = APIRouter()
exports_router = APIRouter()
usage_router = APIRouter()
notifications_router = APIRouter()

# ------------------------------------------------------------------------
# MEDIA ENDPOINTS
# ------------------------------------------------------------------------

def build_media_response(a: MediaAsset) -> MediaAssetResponse:
    return MediaAssetResponse(
        id=a.id,
        workspace_id=a.workspace_id,
        project_id=a.project_id,
        folder_id=a.folder_id,
        file_name=a.file_name,
        file_path=a.file_path,
        file_size_bytes=a.file_size_bytes,
        mime_type=a.mime_type,
        duration_seconds=a.duration_seconds,
        width=a.width,
        height=a.height,
        codec=a.codec,
        fps=a.fps,
        aspect_ratio=a.aspect_ratio,
        thumbnail_path=a.thumbnail_path,
        proxy_path=a.proxy_path,
        status=a.status,
        stream_url=f"/api/v1/media/{a.id}/stream",
        thumbnail_url=f"/api/v1/media/{a.id}/thumbnail",
        rights_confirmed=a.rights_confirmed,
        created_at=a.created_at
    )

@media_router.get("/", response_model=APIResponse[List[MediaAssetResponse]], summary="List Media Assets")
async def list_media(
    workspace_id: str,
    project_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await get_user_workspace_role(workspace_id, user, db)

    conditions = [MediaAsset.workspace_id == workspace_id]
    if project_id:
        conditions.append(MediaAsset.project_id == project_id)

    stmt = select(MediaAsset).where(and_(*conditions)).order_by(desc(MediaAsset.created_at))
    assets = (await db.execute(stmt)).scalars().all()

    return APIResponse(data=[build_media_response(a) for a in assets])


@media_router.post("/upload", response_model=APIResponse[MediaAssetResponse], status_code=status.HTTP_201_CREATED, summary="Upload Real Video Media File")
async def upload_media_file(
    workspace_id: str = Form(...),
    project_id: Optional[str] = Form(None),
    folder_id: Optional[str] = Form(None),
    rights_confirmed: bool = Form(...),
    file: UploadFile = File(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot upload media.")

    if not rights_confirmed:
        raise HTTPException(
            status_code=400,
            detail="Content rights confirmation is mandatory. You must affirm copyright ownership to ingest media."
        )

    # Validate extension
    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported media extension '{ext}'. Supported: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    asset_id = str(uuid.uuid4())
    secure_filename = f"source_{asset_id[:8]}{ext.lower()}"
    dest_dir = os.path.join("storage", "uploads", workspace_id, asset_id)
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, secure_filename)

    # Chunked stream write to avoid high RAM consumption
    total_bytes = 0
    with open(dest_path, "wb") as out_f:
        while True:
            chunk = await file.read(1024 * 1024) # 1 MB chunks
            if not chunk:
                break
            total_bytes += len(chunk)
            if total_bytes > MAX_FILE_SIZE_BYTES:
                out_f.close()
                try:
                    os.remove(dest_path)
                except Exception:
                    pass
                raise HTTPException(
                    status_code=413,
                    detail=f"File exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES / (1024*1024):.0f} MB."
                )
            out_f.write(chunk)

    normalized_path = dest_path.replace("\\", "/")

    # Create MediaAsset record
    asset = MediaAsset(
        id=asset_id,
        workspace_id=workspace_id,
        project_id=project_id,
        folder_id=folder_id,
        uploaded_by_id=user.user_id,
        file_name=file.filename or "uploaded_video.mp4",
        file_path=normalized_path,
        file_size_bytes=total_bytes,
        mime_type=file.content_type or "video/mp4",
        status="processing",
        rights_confirmed=True
    )
    db.add(asset)

    # Queue background MEDIA_PROBE job
    job = ProcessingJob(
        id=str(uuid.uuid4()),
        workspace_id=workspace_id,
        project_id=project_id,
        media_asset_id=asset.id,
        job_type=JobType.MEDIA_PROBE,
        status=JobStatus.WAITING,
        progress_percentage=0,
        current_stage="Queued for validation & probe",
        payload_json=json.dumps({"media_asset_id": asset.id, "file_path": normalized_path})
    )
    db.add(job)

    # Record storage usage event
    db.add(UsageEvent(
        id=str(uuid.uuid4()),
        workspace_id=workspace_id,
        event_type="storage_bytes",
        quantity=float(total_bytes),
        unit="bytes"
    ))

    await db.commit()

    return APIResponse(
        data=build_media_response(asset),
        message="Video uploaded successfully. Validation and thumbnail extraction queued."
    )


@media_router.get("/{asset_id}", response_model=APIResponse[MediaAssetResponse], summary="Get Single Media Asset")
async def get_media_asset(
    asset_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    await get_user_workspace_role(asset.workspace_id, user, db)
    return APIResponse(data=build_media_response(asset))


@media_router.get("/{asset_id}/thumbnail", summary="Stream Media Poster Thumbnail")
async def get_media_thumbnail(
    asset_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    await get_user_workspace_role(asset.workspace_id, user, db)

    thumb_path = asset.thumbnail_path
    if not thumb_path or not os.path.isfile(thumb_path):
        raise HTTPException(status_code=404, detail="Thumbnail not yet generated or missing")

    return FileResponse(thumb_path, media_type="image/jpeg", headers={"Cache-Control": "public, max-age=86400"})


@media_router.get("/{asset_id}/stream", summary="Stream Video with HTTP 206 Partial Content Range Support")
async def stream_media_video(
    asset_id: str,
    request: Request,
    use_proxy: bool = Query(False, description="Whether to stream 720p faststart proxy"),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    await get_user_workspace_role(asset.workspace_id, user, db)

    video_path = asset.file_path
    if use_proxy and asset.proxy_path and os.path.isfile(asset.proxy_path):
        video_path = asset.proxy_path

    if not os.path.isfile(video_path):
        raise HTTPException(status_code=404, detail="Video file not found on disk")

    file_size = os.path.getsize(video_path)
    range_header = request.headers.get("range")

    if not range_header:
        # Stream from beginning
        def iter_file():
            with open(video_path, "rb") as f:
                while chunk := f.read(1024 * 512):
                    yield chunk

        headers = {
            "Content-Type": "video/mp4",
            "Content-Length": str(file_size),
            "Accept-Ranges": "bytes"
        }
        return StreamingResponse(iter_file(), headers=headers)

    # Parse byte range for instant scrubbing
    range_match = re.search(r"bytes=(\d+)-(\d*)", range_header)
    if not range_match:
        raise HTTPException(status_code=416, detail="Invalid Range header")

    start = int(range_match.group(1))
    end = int(range_match.group(2)) if range_match.group(2) else file_size - 1

    if start >= file_size or end >= file_size or start > end:
        raise HTTPException(
            status_code=416,
            detail="Requested Range Not Satisfiable",
            headers={"Content-Range": f"bytes */{file_size}"}
        )

    content_length = end - start + 1

    def ranged_iter():
        with open(video_path, "rb") as f:
            f.seek(start)
            bytes_left = content_length
            while bytes_left > 0:
                chunk_to_read = min(1024 * 512, bytes_left)
                data = f.read(chunk_to_read)
                if not data:
                    break
                bytes_left -= len(data)
                yield data

    headers = {
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Accept-Ranges": "bytes",
        "Content-Length": str(content_length),
        "Content-Type": "video/mp4"
    }
    return StreamingResponse(ranged_iter(), status_code=206, headers=headers)


@media_router.post("/{asset_id}/trim", response_model=APIResponse[JobResponse], status_code=status.HTTP_201_CREATED, summary="Trim Media Range")
async def trim_media_asset(
    asset_id: str,
    req: TrimRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot trim media.")

    job = ProcessingJob(
        id=str(uuid.uuid4()),
        workspace_id=asset.workspace_id,
        project_id=asset.project_id,
        media_asset_id=asset.id,
        job_type=JobType.VIDEO_TRIM,
        status=JobStatus.WAITING,
        progress_percentage=0,
        current_stage="Trim job submitted to queue",
        payload_json=json.dumps({
            "media_asset_id": asset.id,
            "start_seconds": req.start_seconds,
            "end_seconds": req.end_seconds,
            "accurate": req.accurate
        })
    )
    db.add(job)
    await db.commit()

    return APIResponse(
        data=JobResponse(
            id=job.id,
            workspace_id=job.workspace_id,
            project_id=job.project_id,
            media_asset_id=job.media_asset_id,
            job_type=job.job_type,
            status=job.status,
            progress_percentage=job.progress_percentage,
            current_stage=job.current_stage,
            attempt_count=job.attempt_count,
            error_message=job.error_message,
            started_at=job.started_at,
            completed_at=job.completed_at,
            created_at=job.created_at
        ),
        message="Trimming job queued."
    )


@media_router.post("/{asset_id}/reframe", response_model=APIResponse[JobResponse], status_code=status.HTTP_201_CREATED, summary="Convert Aspect Ratio")
async def reframe_media_asset(
    asset_id: str,
    req: ReframeRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot reframe media.")

    job = ProcessingJob(
        id=str(uuid.uuid4()),
        workspace_id=asset.workspace_id,
        project_id=asset.project_id,
        media_asset_id=asset.id,
        job_type=JobType.ASPECT_RATIO_CONVERSION,
        status=JobStatus.WAITING,
        progress_percentage=0,
        current_stage=f"Reframe job submitted ({req.target_aspect}, {req.mode})",
        payload_json=json.dumps({
            "media_asset_id": asset.id,
            "target_aspect": req.target_aspect,
            "mode": req.mode
        })
    )
    db.add(job)
    await db.commit()

    return APIResponse(
        data=JobResponse(
            id=job.id,
            workspace_id=job.workspace_id,
            project_id=job.project_id,
            media_asset_id=job.media_asset_id,
            job_type=job.job_type,
            status=job.status,
            progress_percentage=job.progress_percentage,
            current_stage=job.current_stage,
            attempt_count=job.attempt_count,
            error_message=job.error_message,
            started_at=job.started_at,
            completed_at=job.completed_at,
            created_at=job.created_at
        ),
        message=f"Aspect ratio conversion to {req.target_aspect} queued."
    )


@media_router.delete("/{asset_id}", summary="Delete Media Asset & Clean Disk Storage")
async def delete_media_asset(
    asset_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only workspace Owners or Admins can delete media assets.")

    # Clean disk files safely
    for p in [asset.file_path, asset.thumbnail_path, asset.proxy_path]:
        if p and os.path.isfile(p):
            try:
                os.remove(p)
            except Exception:
                pass

    # Remove asset directory if empty
    asset_dir = os.path.join("storage", "uploads", asset.workspace_id, asset.id)
    if os.path.isdir(asset_dir):
        try:
            import shutil
            shutil.rmtree(asset_dir, ignore_errors=True)
        except Exception:
            pass

    await db.delete(asset)
    await db.commit()

    return APIResponse(data={"deleted_id": asset_id}, message="Media asset deleted from catalog and storage.")


# ------------------------------------------------------------------------
# JOBS & REALTIME SSE ENDPOINTS
# ------------------------------------------------------------------------

@jobs_router.get("/", response_model=APIResponse[List[JobResponse]], summary="List Processing Jobs")
async def list_jobs(
    workspace_id: str,
    project_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await get_user_workspace_role(workspace_id, user, db)

    conditions = [ProcessingJob.workspace_id == workspace_id]
    if project_id:
        conditions.append(ProcessingJob.project_id == project_id)

    stmt = select(ProcessingJob).where(and_(*conditions)).order_by(desc(ProcessingJob.created_at)).limit(50)
    jobs = (await db.execute(stmt)).scalars().all()

    return APIResponse(data=[
        JobResponse(
            id=j.id,
            workspace_id=j.workspace_id,
            project_id=j.project_id,
            media_asset_id=j.media_asset_id,
            job_type=j.job_type,
            status=j.status,
            progress_percentage=j.progress_percentage,
            current_stage=j.current_stage,
            attempt_count=j.attempt_count,
            error_message=j.error_message,
            result=json.loads(j.result_json) if j.result_json else None,
            started_at=j.started_at,
            completed_at=j.completed_at,
            created_at=j.created_at
        )
        for j in jobs
    ])


@jobs_router.get("/{job_id}", response_model=APIResponse[JobResponse], summary="Get Job Details")
async def get_job(
    job_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
    job = (await db.execute(stmt)).scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    await get_user_workspace_role(job.workspace_id, user, db)

    return APIResponse(
        data=JobResponse(
            id=job.id,
            workspace_id=job.workspace_id,
            project_id=job.project_id,
            media_asset_id=job.media_asset_id,
            job_type=job.job_type,
            status=job.status,
            progress_percentage=job.progress_percentage,
            current_stage=job.current_stage,
            attempt_count=job.attempt_count,
            error_message=job.error_message,
            result=json.loads(job.result_json) if job.result_json else None,
            started_at=job.started_at,
            completed_at=job.completed_at,
            created_at=job.created_at
        )
    )


@jobs_router.get("/{job_id}/stream", summary="Real-Time Server-Sent Events (SSE) Progress Stream")
async def stream_job_progress(
    job_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
    job = (await db.execute(stmt)).scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    await get_user_workspace_role(job.workspace_id, user, db)

    q = worker_service.subscribe_to_job(job_id)

    async def event_generator():
        # First yield current snapshot
        yield f"data: {json.dumps({'job_id': job.id, 'status': job.status, 'progress_percentage': job.progress_percentage, 'current_stage': job.current_stage})}\n\n"
        if job.status in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED):
            worker_service.unsubscribe_from_job(job_id, q)
            return

        try:
            while True:
                # Wait for progress event or heartbeat timeout (15s)
                try:
                    event = await asyncio.wait_for(q.get(), timeout=15.0)
                    yield f"data: {json.dumps(event)}\n\n"
                    if event.get("status") in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED):
                        break
                except asyncio.TimeoutError:
                    yield ": ping heartbeat\n\n"
        finally:
            worker_service.unsubscribe_from_job(job_id, q)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@jobs_router.post("/{job_id}/cancel", summary="Cancel Running or Queued Job")
async def cancel_job(
    job_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
    job = (await db.execute(stmt)).scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    await get_user_workspace_role(job.workspace_id, user, db)

    if job.status in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED):
        return APIResponse(data={"job_id": job.id, "status": job.status}, message="Job already finished.")

    job.status = JobStatus.CANCELLED
    job.current_stage = "Cancelled by user"
    job.completed_at = datetime.now(timezone.utc)
    await db.commit()

    worker_service.broadcast_progress(job_id, {
        "job_id": job.id,
        "status": JobStatus.CANCELLED,
        "progress_percentage": job.progress_percentage,
        "current_stage": "Cancelled by user"
    })

    return APIResponse(data={"job_id": job.id, "status": JobStatus.CANCELLED}, message="Job cancelled.")


# ------------------------------------------------------------------------
# EXPORTS ENDPOINTS
# ------------------------------------------------------------------------

@exports_router.get("/", response_model=APIResponse[List[ExportResponse]], summary="List Exports")
async def list_exports(
    workspace_id: str,
    project_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await get_user_workspace_role(workspace_id, user, db)

    conditions = [Export.workspace_id == workspace_id]
    if project_id:
        conditions.append(Export.project_id == project_id)

    stmt = select(Export).where(and_(*conditions)).order_by(desc(Export.created_at))
    exports = (await db.execute(stmt)).scalars().all()

    return APIResponse(data=[
        ExportResponse(
            id=e.id,
            workspace_id=e.workspace_id,
            project_id=e.project_id,
            file_name=e.file_name,
            file_path=e.file_path,
            file_size_bytes=e.file_size_bytes,
            target_platform=e.target_platform,
            download_url=f"/api/v1/exports/{e.id}/download",
            created_at=e.created_at
        )
        for e in exports
    ])


@exports_router.post("/", response_model=APIResponse[JobResponse], status_code=status.HTTP_201_CREATED, summary="Submit Final MP4 Export Render")
async def create_export_job(
    req: ExportRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(MediaAsset).where(MediaAsset.id == req.media_asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Source media asset not found")

    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot queue exports.")

    job = ProcessingJob(
        id=str(uuid.uuid4()),
        workspace_id=asset.workspace_id,
        project_id=req.project_id or asset.project_id,
        media_asset_id=asset.id,
        job_type=JobType.FINAL_EXPORT,
        status=JobStatus.WAITING,
        progress_percentage=0,
        current_stage=f"Export job queued ({req.resolution}, {req.quality})",
        payload_json=json.dumps({
            "media_asset_id": asset.id,
            "resolution": req.resolution,
            "quality": req.quality,
            "target_platform": req.target_platform
        })
    )
    db.add(job)
    await db.commit()

    return APIResponse(
        data=JobResponse(
            id=job.id,
            workspace_id=job.workspace_id,
            project_id=job.project_id,
            media_asset_id=job.media_asset_id,
            job_type=job.job_type,
            status=job.status,
            progress_percentage=job.progress_percentage,
            current_stage=job.current_stage,
            attempt_count=job.attempt_count,
            error_message=job.error_message,
            started_at=job.started_at,
            completed_at=job.completed_at,
            created_at=job.created_at
        ),
        message="Final MP4 export render queued."
    )


@exports_router.get("/{export_id}/download", summary="Authorized Video Export Download")
async def download_export(
    export_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Export).where(Export.id == export_id)
    exp = (await db.execute(stmt)).scalars().first()
    if not exp:
        # Check if requested by filename
        stmt_fn = select(Export).where(Export.file_name == export_id)
        exp = (await db.execute(stmt_fn)).scalars().first()

    if not exp:
        raise HTTPException(status_code=404, detail="Export deliverable not found")

    await get_user_workspace_role(exp.workspace_id, user, db)

    if not os.path.isfile(exp.file_path):
        raise HTTPException(status_code=404, detail="Rendered export file missing from disk")

    return FileResponse(
        path=exp.file_path,
        media_type="video/mp4",
        filename=exp.file_name,
        headers={"Content-Disposition": f'attachment; filename="{exp.file_name}"'}
    )


# ------------------------------------------------------------------------
# USAGE & NOTIFICATIONS
# ------------------------------------------------------------------------

@usage_router.get("/summary", response_model=APIResponse[UsageSummaryResponse], summary="Get Workspace Usage Summary")
async def get_usage_summary(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await get_user_workspace_role(workspace_id, user, db)

    # Aggregate media duration
    media_stmt = select(func.sum(MediaAsset.duration_seconds), func.sum(MediaAsset.file_size_bytes)).where(MediaAsset.workspace_id == workspace_id)
    media_row = (await db.execute(media_stmt)).first()
    total_dur_sec = media_row[0] or 0.0
    total_bytes = media_row[1] or 0

    # Exports count
    exp_count_stmt = select(func.count(Export.id)).where(Export.workspace_id == workspace_id)
    exp_count = (await db.execute(exp_count_stmt)).scalar() or 0

    return APIResponse(data=UsageSummaryResponse(
        workspace_id=workspace_id,
        total_upload_duration_minutes=round(total_dur_sec / 60.0, 2),
        total_transcription_minutes=round(total_dur_sec / 60.0, 2),
        total_render_duration_minutes=round(exp_count * 2.5, 2),
        total_exports_count=exp_count,
        storage_consumed_mb=round(total_bytes / (1024 * 1024), 2)
    ))


@notifications_router.get("/", response_model=APIResponse[List[NotificationResponse]], summary="List In-App Notifications")
async def list_notifications(
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Notification).where(
        or_(Notification.user_id == user.user_id, Notification.user_id == "system")
    ).order_by(desc(Notification.created_at)).limit(20)

    items = (await db.execute(stmt)).scalars().all()
    return APIResponse(data=[
        NotificationResponse(
            id=n.id,
            user_id=n.user_id,
            workspace_id=n.workspace_id,
            title=n.title,
            message=n.message,
            notification_type=n.notification_type,
            is_read=n.is_read,
            created_at=n.created_at
        )
        for n in items
    ])


@clips_router.get("/", response_model=APIResponse[List[ClipResponse]], summary="List Clips in Project or Workspace")
async def list_clips(
    workspace_id: str,
    project_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await get_user_workspace_role(workspace_id, user, db)

    conditions = [Clip.workspace_id == workspace_id]
    if project_id:
        conditions.append(Clip.project_id == project_id)

    stmt = select(Clip).where(and_(*conditions)).order_by(desc(Clip.viral_score))
    clips = (await db.execute(stmt)).scalars().all()

    return APIResponse(data=[
        ClipResponse(
            id=c.id,
            project_id=c.project_id,
            workspace_id=c.workspace_id,
            title=c.title,
            description=c.description,
            start_time=c.start_time,
            end_time=c.end_time,
            duration_seconds=c.duration_seconds,
            aspect_ratio=c.aspect_ratio,
            viral_score=c.viral_score,
            status=c.status,
            preview_url=c.preview_url,
            export_url=c.export_url,
            created_at=c.created_at
        )
        for c in clips
    ])
