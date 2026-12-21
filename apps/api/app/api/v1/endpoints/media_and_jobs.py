import os
import re
import json
import uuid
import asyncio
from typing import Any, Dict, List, Optional, Generator
from datetime import datetime, timezone
from pydantic import BaseModel, Field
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

from app.config.settings import settings
from app.core.database import get_db
from app.core.dependencies import (
    get_current_user,
    AuthenticatedUser,
    get_user_workspace_role,
    resolve_workspace_project_id,
)
from app.core.storage_security import (
    resolve_safe_storage_path,
    sanitize_filename,
    validate_audio_magic_bytes,
    validate_image_magic_bytes,
    validate_video_magic_bytes,
)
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

    # Validate workspace ownership of linked project/folder
    if project_id:
        proj = (await db.execute(select(Project).where(Project.id == project_id))).scalars().first()
        if not proj or proj.workspace_id != workspace_id:
            raise HTTPException(status_code=403, detail="Project does not belong to target workspace.")

    if folder_id:
        fld = (await db.execute(select(MediaFolder).where(MediaFolder.id == folder_id))).scalars().first()
        if not fld or fld.workspace_id != workspace_id:
            raise HTTPException(status_code=403, detail="Folder does not belong to target workspace.")

    # Validate extension
    safe_original_name = sanitize_filename(file.filename, default="uploaded_video.mp4")
    _, ext = os.path.splitext(safe_original_name)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported media extension '{ext}'. Supported: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    # Read first chunk and verify container magic bytes BEFORE writing to disk
    first_chunk = await file.read(1024 * 1024)
    if not first_chunk or not validate_video_magic_bytes(first_chunk[:512], ext):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file content failed container magic-byte validation."
        )

    if len(first_chunk) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds maximum allowed size of {MAX_FILE_SIZE_BYTES / (1024*1024):.0f} MB."
        )

    asset_id = str(uuid.uuid4())
    secure_filename = f"source_{asset_id[:8]}{ext.lower()}"
    try:
        dest_dir = resolve_safe_storage_path(
            settings.STORAGE_UPLOADS,
            os.path.join(workspace_id, asset_id),
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid storage destination.")

    os.makedirs(dest_dir, exist_ok=True)
    dest_path = resolve_safe_storage_path(dest_dir, secure_filename)

    # Chunked stream write to avoid high RAM consumption
    total_bytes = len(first_chunk)
    with open(dest_path, "wb") as out_f:
        out_f.write(first_chunk)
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
        file_name=safe_original_name,
        file_path=normalized_path,
        file_size_bytes=total_bytes,
        mime_type=file.content_type or "video/mp4",
        status="processing",
        rights_confirmed=True
    )
    db.add(asset)
    await db.flush()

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
        payload_json=json.dumps({"media_asset_id": asset.id})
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


_IMAGE_ASSET_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
_AUDIO_ASSET_EXTS = {".wav", ".mp3", ".ogg", ".m4a", ".aac"}
_LOTTIE_ASSET_EXTS = {".json", ".lottie"}


@media_router.post("/assets/upload", response_model=APIResponse[MediaAssetResponse], status_code=status.HTTP_201_CREATED, summary="Upload Verified Image, Vector, Lottie or Audio Creative Asset")
async def upload_creative_asset(
    workspace_id: str = Form(...),
    project_id: Optional[str] = Form(None),
    folder_id: Optional[str] = Form(None),
    file: UploadFile = File(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from engines.security.guards import inspect_image_dimensions, sanitize_svg_bytes, validate_lottie_bytes

    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot upload creative assets.")

    if project_id:
        proj = (await db.execute(select(Project).where(Project.id == project_id))).scalar_one_or_none()
        if not proj or proj.workspace_id != workspace_id:
            raise HTTPException(status_code=403, detail="Project does not belong to target workspace.")

    safe_name = sanitize_filename(file.filename, default="asset_file.png")
    _, ext = os.path.splitext(safe_name)
    ext_l = ext.lower()
    is_svg = ext_l == ".svg"
    is_lottie = ext_l in _LOTTIE_ASSET_EXTS
    is_image = ext_l in _IMAGE_ASSET_EXTS and not is_svg
    is_audio = ext_l in _AUDIO_ASSET_EXTS
    if not (is_image or is_audio or is_svg or is_lottie):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported asset extension '{ext}'. Allowed: PNG/JPEG/WEBP/SVG, JSON/LOTTIE, WAV/MP3/OGG/M4A/AAC.",
        )

    payload = await file.read(25 * 1024 * 1024 + 1)
    if not payload or len(payload) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Creative asset must be non-empty and <= 25 MB.")

    width: Optional[int] = None
    height: Optional[int] = None
    duration_seconds: float = 0.0

    if is_svg:
        try:
            payload = sanitize_svg_bytes(payload)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    elif is_lottie:
        try:
            lmeta = validate_lottie_bytes(payload, filename=safe_name)
            width = lmeta.get("width")
            height = lmeta.get("height")
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    else:
        valid_magic = (
            validate_image_magic_bytes(payload[:512], ext_l)
            if is_image
            else validate_audio_magic_bytes(payload[:512], ext_l)
        )
        if not valid_magic:
            raise HTTPException(status_code=400, detail="Uploaded asset failed container magic-byte verification.")
        if is_image:
            try:
                inspect_image_dimensions(payload)
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=str(exc)) from exc

    asset_id = str(uuid.uuid4())
    secure_filename = f"asset_{asset_id[:8]}{ext_l}"
    dest_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, os.path.join(workspace_id, asset_id))
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = resolve_safe_storage_path(dest_dir, secure_filename)
    with open(dest_path, "wb") as fh:
        fh.write(payload)

    if is_image:
        import cv2
        img = await asyncio.to_thread(cv2.imread, dest_path, cv2.IMREAD_COLOR)
        if img is None:
            os.remove(dest_path)
            raise HTTPException(status_code=400, detail="Uploaded image could not be decoded safely.")
        height, width = int(img.shape[0]), int(img.shape[1])
    elif ext_l == ".wav":
        from engines.rendering.audio.audio_processor import probe_wav_metadata
        try:
            wmeta = await asyncio.to_thread(probe_wav_metadata, dest_path)
            duration_seconds = float(wmeta["duration_seconds"])
        except Exception as exc:
            os.remove(dest_path)
            raise HTTPException(status_code=400, detail=f"Invalid WAV asset: {exc}") from exc

    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
        ".json": "application/json",
        ".lottie": "application/zip",
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".ogg": "audio/ogg",
        ".m4a": "audio/mp4",
        ".aac": "audio/aac",
    }
    asset = MediaAsset(
        id=asset_id,
        workspace_id=workspace_id,
        project_id=project_id,
        folder_id=folder_id,
        uploaded_by_id=user.user_id,
        file_name=safe_name,
        file_path=dest_path.replace("\\", "/"),
        file_size_bytes=len(payload),
        mime_type=mime_map.get(ext_l, file.content_type or "application/octet-stream"),
        duration_seconds=duration_seconds,
        width=width,
        height=height,
        thumbnail_path=dest_path.replace("\\", "/") if is_image else None,
        status="ready",
        rights_confirmed=True,
    )
    db.add(asset)
    db.add(
        UsageEvent(
            id=str(uuid.uuid4()),
            workspace_id=workspace_id,
            event_type="storage_bytes",
            quantity=float(len(payload)),
            unit="bytes",
        )
    )
    await db.commit()
    await db.refresh(asset)
    return APIResponse(data=build_media_response(asset), message="Creative asset verified and stored.")


@media_router.get("/video-effects", response_model=APIResponse[Dict[str, Any]], summary="List Supported FFmpeg Video Transitions, Motion, Blur, LUTs & Captions")
async def list_video_effects_endpoint():
    from engines.rendering.video_composer import list_video_effects_catalog

    return APIResponse(data=list_video_effects_catalog())


class ComposeTimelineClip(BaseModel):
    media_asset_id: str
    start_sec: float = Field(default=0.0, ge=0.0)
    end_sec: Optional[float] = None
    speed: float = Field(default=1.0, ge=0.5, le=2.0)


class ComposeTimelineRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    clips: List[ComposeTimelineClip] = Field(..., min_length=1, max_length=12)
    aspect_ratio: str = "9:16"
    container: str = "webm"  # webm | mp4
    overlay_text: Optional[str] = Field(default=None, max_length=80)
    overlay_image_asset_id: Optional[str] = None
    audio_asset_id: Optional[str] = None
    audio_volume: float = Field(default=0.85, ge=0.0, le=3.0)
    transition_sec: float = Field(default=0.0, ge=0.0, le=3.0)
    transition_style: str = "fade"
    reframe_mode: str = "fit"  # fit | active
    subtitle_srt: Optional[str] = None
    caption_preset: str = "viral_karaoke"
    speed_ramp: str = "constant"
    motion_effect: str = "none"
    motion_intensity: float = Field(default=0.6, ge=0.0, le=1.0)
    blur_mode: str = "none"
    blur_strength: float = Field(default=0.0, ge=0.0, le=20.0)
    color_preset: str = "none"
    brightness: float = Field(default=0.0, ge=-0.5, le=0.5)
    contrast: float = Field(default=1.0, ge=0.3, le=2.0)
    saturation: float = Field(default=1.0, ge=0.0, le=2.5)
    text_animation: str = "static_bottom"
    save_to_assets: bool = False


@media_router.post("/compose-timeline", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Render Multi-Clip Video Timeline with Aspect Reframe & Overlays")
async def compose_video_timeline_endpoint(
    req: ComposeTimelineRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from engines.rendering.video_composer import compose_video_timeline

    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot compose video exports.")

    clip_ids = [c.media_asset_id for c in req.clips]
    rows = (
        await db.execute(
            select(MediaAsset).where(MediaAsset.workspace_id == req.workspace_id, MediaAsset.id.in_(clip_ids))
        )
    ).scalars().all()
    row_map = {r.id: r for r in rows}

    resolved_clips: List[Dict[str, Any]] = []
    for c in req.clips:
        asset = row_map.get(c.media_asset_id)
        if not asset:
            raise HTTPException(status_code=404, detail=f"Video clip asset '{c.media_asset_id}' not found in workspace.")
        src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
        resolved_clips.append({"path": src_path, "start_sec": c.start_sec, "end_sec": c.end_sec, "speed": c.speed})

    ov_img_path: Optional[str] = None
    if req.overlay_image_asset_id:
        img_asset = (
            await db.execute(
                select(MediaAsset).where(
                    MediaAsset.workspace_id == req.workspace_id,
                    MediaAsset.id == req.overlay_image_asset_id,
                )
            )
        ).scalar_one_or_none()
        if not img_asset:
            raise HTTPException(status_code=404, detail="Overlay image asset not found in workspace.")
        ov_img_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, img_asset.file_path)

    aud_path: Optional[str] = None
    if req.audio_asset_id:
        aud_asset = (
            await db.execute(
                select(MediaAsset).where(
                    MediaAsset.workspace_id == req.workspace_id,
                    MediaAsset.id == req.audio_asset_id,
                )
            )
        ).scalar_one_or_none()
        if not aud_asset:
            raise HTTPException(status_code=404, detail="Audio asset not found in workspace.")
        aud_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, aud_asset.file_path)

    ext = "mp4" if req.container.lower() == "mp4" else "webm"
    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(req.workspace_id, "video_timelines"))
    os.makedirs(out_dir, exist_ok=True)
    out_name = f"timeline_{uuid.uuid4().hex[:10]}.{ext}"
    out_path = resolve_safe_storage_path(out_dir, out_name)

    try:
        meta = await compose_video_timeline(
            clips=resolved_clips,
            output_path=out_path,
            aspect_ratio=req.aspect_ratio,
            overlay_text=req.overlay_text,
            overlay_image_path=ov_img_path,
            audio_path=aud_path,
            audio_volume=req.audio_volume,
            transition_sec=req.transition_sec,
            transition_style=req.transition_style,
            reframe_mode=req.reframe_mode,
            subtitle_srt=req.subtitle_srt,
            caption_preset=req.caption_preset,
            speed_ramp=req.speed_ramp,
            motion_effect=req.motion_effect,
            motion_intensity=req.motion_intensity,
            blur_mode=req.blur_mode,
            blur_strength=req.blur_strength,
            color_preset=req.color_preset,
            brightness=req.brightness,
            contrast=req.contrast,
            saturation=req.saturation,
            text_animation=req.text_animation,
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Timeline compose failed: {exc}") from exc

    exp_id = str(uuid.uuid4())
    proj_id = await resolve_workspace_project_id(
        req.workspace_id,
        req.project_id or row_map[req.clips[0].media_asset_id].project_id,
        user.user_id,
        db,
    )
    db.add(
        Export(
            id=exp_id,
            workspace_id=req.workspace_id,
            project_id=proj_id,
            file_name=out_name,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=meta["file_size_bytes"],
            target_platform=req.aspect_ratio,
            download_url=f"/api/v1/exports/{exp_id}/download",
        )
    )
    saved_asset_id: Optional[str] = None
    if req.save_to_assets:
        saved_asset_id = str(uuid.uuid4())
        db.add(
            MediaAsset(
                id=saved_asset_id,
                workspace_id=req.workspace_id,
                project_id=proj_id,
                file_name=out_name,
                file_path=out_path.replace("\\", "/"),
                file_size_bytes=meta["file_size_bytes"],
                mime_type="video/webm" if ext == "webm" else "video/mp4",
                media_type="video",
                duration_seconds=meta.get("duration_seconds", 0.0),
                aspect_ratio=req.aspect_ratio,
                source_type="generated_timeline",
                rights_confirmed=True,
            )
        )
    await db.commit()
    return APIResponse(
        data={
            "export_id": exp_id,
            "asset_id": saved_asset_id,
            "file_name": out_name,
            "download_url": f"/api/v1/exports/{exp_id}/download",
            **meta,
        },
        message=f"Rendered {req.aspect_ratio} {ext.upper()} timeline cleanly.",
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

    if not asset.thumbnail_path:
        raise HTTPException(status_code=404, detail="Thumbnail not yet generated or missing")

    try:
        thumb_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.thumbnail_path)
    except ValueError:
        raise HTTPException(status_code=403, detail="Invalid thumbnail path.")

    if not os.path.isfile(thumb_path):
        raise HTTPException(status_code=404, detail="Thumbnail not yet generated or missing")

    import mimetypes
    guessed_mime = mimetypes.guess_type(thumb_path)[0] or "image/jpeg"
    return FileResponse(thumb_path, media_type=guessed_mime, headers={"Cache-Control": "private, max-age=3600"})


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

    raw_path = asset.file_path
    if use_proxy and asset.proxy_path:
        try:
            proxy_candidate = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.proxy_path)
            if os.path.isfile(proxy_candidate):
                raw_path = proxy_candidate
        except ValueError:
            pass

    try:
        video_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, raw_path)
    except ValueError:
        raise HTTPException(status_code=403, detail="Invalid media storage path.")

    if not os.path.isfile(video_path):
        raise HTTPException(status_code=404, detail="Video file not found on disk")

    file_size = os.path.getsize(video_path)
    range_header = request.headers.get("range")
    ext_lower = os.path.splitext(video_path)[1].lower()
    stream_mime_map = {
        ".mp4": "video/mp4",
        ".webm": "video/webm",
        ".mov": "video/quicktime",
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".ogg": "audio/ogg",
        ".m4a": "audio/mp4",
        ".aac": "audio/aac",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".svg": "image/svg+xml",
        ".json": "application/json",
    }
    media_type = stream_mime_map.get(ext_lower) or (asset.mime_type or "application/octet-stream")
    base_sec_headers = {"X-Content-Type-Options": "nosniff"}
    if media_type == "image/svg+xml" or ext_lower == ".svg":
        # Defense-in-depth: prevent SVG active script execution even on direct stream navigation
        base_sec_headers["Content-Security-Policy"] = "default-src 'none'; sandbox; style-src 'unsafe-inline'"

    if not range_header:
        # Stream from beginning
        def iter_file():
            with open(video_path, "rb") as f:
                while chunk := f.read(1024 * 512):
                    yield chunk

        headers = {
            "Content-Type": media_type,
            "Content-Length": str(file_size),
            "Accept-Ranges": "bytes",
            **base_sec_headers,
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
        "Content-Type": media_type,
        **base_sec_headers,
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
    force: bool = False,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    from app.models.creative import SceneDocument

    stmt = select(MediaAsset).where(MediaAsset.id == asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only workspace Owners or Admins can delete media assets.")

    if not force:
        scene_rows = (
            await db.execute(select(SceneDocument).where(SceneDocument.workspace_id == asset.workspace_id))
        ).scalars().all()
        ref_scenes = [s.id for s in scene_rows if asset_id in (s.scene_json or "")]
        active_jobs = (
            await db.execute(
                select(ProcessingJob).where(
                    ProcessingJob.media_asset_id == asset_id,
                    ProcessingJob.status.in_(["waiting", "queued", "processing"]),
                )
            )
        ).scalars().all()
        if ref_scenes or active_jobs:
            raise HTTPException(
                status_code=409,
                detail=f"Asset is referenced by {len(ref_scenes)} scene(s) and {len(active_jobs)} active job(s). Pass force=true to delete.",
            )

    # Clean disk files safely within storage root
    for p in [asset.file_path, asset.thumbnail_path, asset.proxy_path]:
        if p:
            try:
                safe_p = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, p)
                if os.path.isfile(safe_p):
                    os.remove(safe_p)
            except Exception:
                pass

    # Remove asset directory if inside storage uploads root
    try:
        asset_dir = resolve_safe_storage_path(
            settings.STORAGE_UPLOADS,
            os.path.join(asset.workspace_id, asset.id),
        )
        if os.path.isdir(asset_dir):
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

@jobs_router.get("/hardware-profile", response_model=APIResponse[Dict[str, Any]], summary="Inspect Runtime CPU/RAM Profile & Job Hardware Advisories")
async def get_jobs_hardware_profile(
    user: AuthenticatedUser = Depends(get_current_user),
):
    from engines.rendering.utils.ffmpeg_base import get_hardware_profile

    _ = user
    return APIResponse(data=get_hardware_profile())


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

    role = await get_user_workspace_role(job.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot cancel processing jobs.")

    if job.status in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED):
        return APIResponse(data={"job_id": job.id, "status": job.status}, message="Job already finished.")

    job.status = JobStatus.CANCELLED
    job.current_stage = "Cancelled by user"
    job.completed_at = datetime.now(timezone.utc)
    await db.commit()

    await worker_service.cancel_job(job_id)

    worker_service.broadcast_progress(job_id, {
        "job_id": job.id,
        "status": JobStatus.CANCELLED,
        "progress_percentage": job.progress_percentage,
        "current_stage": "Cancelled by user"
    })

    return APIResponse(data={"job_id": job.id, "status": JobStatus.CANCELLED}, message="Job cancelled.")


@jobs_router.post("/{job_id}/retry", response_model=APIResponse[JobResponse], summary="Idempotently Retry Failed or Cancelled Job")
async def retry_job(
    job_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.models.ai import JobAttempt

    stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
    job = (await db.execute(stmt)).scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    role = await get_user_workspace_role(job.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot retry processing jobs.")

    if job.status in (JobStatus.WAITING, JobStatus.QUEUED, JobStatus.PROCESSING):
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
                created_at=job.created_at,
            ),
            message="Job already active; idempotent no-op.",
        )

    if job.status == JobStatus.COMPLETED:
        raise HTTPException(status_code=409, detail="Completed jobs cannot be retried.")

    if job.attempt_count >= 5:
        raise HTTPException(status_code=429, detail="Maximum retry limit (5 attempts) reached for this job.")

    db.add(
        JobAttempt(
            id=str(uuid.uuid4()),
            job_id=job.id,
            attempt_number=job.attempt_count,
            error_details=job.error_message or f"Prior status: {job.status}",
        )
    )
    job.attempt_count += 1
    job.status = JobStatus.WAITING
    job.progress_percentage = 0
    job.current_stage = f"Retry #{job.attempt_count} queued"
    job.error_message = None
    job.completed_at = None
    await db.commit()
    await db.refresh(job)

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
            created_at=job.created_at,
        ),
        message=f"Job queued for retry (attempt {job.attempt_count}).",
    )


@jobs_router.post("/recover-stale", summary="Recover Interrupted Processing Jobs")
async def recover_stale_jobs(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    stmt = select(ProcessingJob).where(
        ProcessingJob.workspace_id == workspace_id,
        ProcessingJob.status == JobStatus.PROCESSING,
    )
    stale_jobs = (await db.execute(stmt)).scalars().all()
    recovered_ids = []
    now = datetime.now(timezone.utc)
    for j in stale_jobs:
        j.status = JobStatus.FAILED
        j.current_stage = "Interrupted by worker restart"
        j.error_message = "Job was interrupted mid-execution and marked failed for safe retry."
        j.completed_at = now
        recovered_ids.append(j.id)
    if recovered_ids:
        await db.commit()
    return APIResponse(data={"recovered_count": len(recovered_ids), "job_ids": recovered_ids})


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

    if req.project_id:
        proj = (await db.execute(select(Project).where(Project.id == req.project_id))).scalars().first()
        if not proj or proj.workspace_id != asset.workspace_id:
            raise HTTPException(status_code=403, detail="Target project does not belong to source media workspace.")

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

    try:
        safe_exp_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, exp.file_path)
    except ValueError:
        raise HTTPException(status_code=403, detail="Invalid export file path.")

    if not os.path.isfile(safe_exp_path):
        raise HTTPException(status_code=404, detail="Rendered export file missing from disk")

    safe_name = sanitize_filename(exp.file_name, default="export.mp4")
    media_type = "video/webm" if safe_name.lower().endswith(".webm") else "video/mp4"
    return FileResponse(
        path=safe_exp_path,
        media_type=media_type,
        filename=safe_name,
        headers={"Content-Disposition": f'attachment; filename="{safe_name}"'}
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


@usage_router.get("/analytics", response_model=APIResponse[Dict[str, Any]], summary="Creator Analytics From Real Workspace Database Events")
async def get_creator_analytics(
    workspace_id: str,
    project_id: Optional[str] = None,
    days: int = Query(default=30, ge=1, le=365),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from datetime import timedelta
    from app.models.creative import (
        BatchItem,
        BatchJob,
        BrandDNAVersion,
        Campaign,
        CopyDocument,
        SceneDocument,
        WorkflowRun,
    )

    await get_user_workspace_role(workspace_id, user, db)
    since = datetime.now(timezone.utc) - timedelta(days=days)

    proj_q = select(Project).where(Project.workspace_id == workspace_id, Project.created_at >= since)
    brand_q = select(BrandDNAVersion).where(BrandDNAVersion.workspace_id == workspace_id, BrandDNAVersion.created_at >= since)
    asset_q = select(MediaAsset).where(MediaAsset.workspace_id == workspace_id, MediaAsset.created_at >= since)
    scene_q = select(SceneDocument).where(SceneDocument.workspace_id == workspace_id, SceneDocument.created_at >= since)
    camp_q = select(Campaign).where(Campaign.workspace_id == workspace_id, Campaign.created_at >= since)
    wf_q = select(WorkflowRun).where(WorkflowRun.workspace_id == workspace_id, WorkflowRun.created_at >= since)
    batch_q = select(BatchJob).where(BatchJob.workspace_id == workspace_id, BatchJob.created_at >= since)
    exp_q = select(Export).where(Export.workspace_id == workspace_id, Export.created_at >= since)
    job_q = select(ProcessingJob).where(ProcessingJob.workspace_id == workspace_id, ProcessingJob.created_at >= since)
    copy_q = select(CopyDocument).where(CopyDocument.workspace_id == workspace_id, CopyDocument.created_at >= since)

    if project_id:
        proj_q = proj_q.where(Project.id == project_id)
        asset_q = asset_q.where(MediaAsset.project_id == project_id)
        scene_q = scene_q.where(SceneDocument.project_id == project_id)
        camp_q = camp_q.where(Campaign.project_id == project_id)
        wf_q = wf_q.where(WorkflowRun.project_id == project_id)
        batch_q = batch_q.where(BatchJob.project_id == project_id)
        exp_q = exp_q.where(Export.project_id == project_id)
        job_q = job_q.where(ProcessingJob.project_id == project_id)
        copy_q = copy_q.where(CopyDocument.project_id == project_id)

    projs = (await db.execute(proj_q)).scalars().all()
    brands = (await db.execute(brand_q)).scalars().all()
    assets = (await db.execute(asset_q)).scalars().all()
    scenes = (await db.execute(scene_q)).scalars().all()
    camps = (await db.execute(camp_q)).scalars().all()
    wfs = (await db.execute(wf_q)).scalars().all()
    batches = (await db.execute(batch_q)).scalars().all()
    exports = (await db.execute(exp_q)).scalars().all()
    jobs = (await db.execute(job_q)).scalars().all()
    copies = (await db.execute(copy_q)).scalars().all()

    batch_item_conds = [BatchItem.workspace_id == workspace_id, BatchItem.created_at >= since]
    batch_items = (await db.execute(select(BatchItem).where(*batch_item_conds))).scalars().all()

    usage_rows = (
        await db.execute(
            select(UsageEvent).where(UsageEvent.workspace_id == workspace_id, UsageEvent.created_at >= since)
        )
    ).scalars().all()

    format_breakdown: Dict[str, Dict[str, Any]] = {}
    daily_buckets: Dict[str, Dict[str, int]] = {}

    def _bump_day(dt_val: Optional[datetime], key: str) -> None:
        if not dt_val:
            return
        dkey = dt_val.strftime("%Y-%m-%d")
        row = daily_buckets.setdefault(dkey, {"scenes": 0, "exports": 0, "campaigns": 0, "ai_calls": 0})
        row[key] += 1

    for sc in scenes:
        _bump_day(sc.created_at, "scenes")
    for cp in camps:
        _bump_day(cp.created_at, "campaigns")

    total_export_bytes = 0
    for ex in exports:
        fmt = (os.path.splitext(ex.file_name or "")[1].lstrip(".") or "other").lower()
        ent = format_breakdown.setdefault(fmt, {"count": 0, "bytes": 0})
        ent["count"] += 1
        ent["bytes"] += int(ex.file_size_bytes or 0)
        total_export_bytes += int(ex.file_size_bytes or 0)
        _bump_day(ex.created_at, "exports")

    ai_requests_by_mode: Dict[str, int] = {}
    for cdoc in copies:
        m = cdoc.generation_mode or "deterministic_rule_engine"
        ai_requests_by_mode[m] = ai_requests_by_mode.get(m, 0) + 1
        _bump_day(cdoc.created_at, "ai_calls")
    for ev in usage_rows:
        if ev.event_type in ("ai_brief_generation", "ai_brand_voice_generation"):
            m = ev.unit or "deterministic_rule_engine"
            ai_requests_by_mode[m] = ai_requests_by_mode.get(m, 0) + 1
            _bump_day(ev.created_at, "ai_calls")

    failures: List[Dict[str, str]] = []
    failed_jobs = 0
    succeeded_jobs = 0
    for j in jobs:
        if j.status == "completed":
            succeeded_jobs += 1
        elif j.status == "failed":
            failed_jobs += 1
            failures.append({"source": f"job:{j.job_type}", "error": (j.error_message or "Failed")[:180]})

    for wf in wfs:
        if wf.status == "failed":
            failed_jobs += 1
            failures.append({"source": f"workflow:{wf.campaign_name}", "error": "Workflow step failed"})
        elif wf.status == "completed":
            succeeded_jobs += 1

    for bi in batch_items:
        if bi.status == "failed":
            failed_jobs += 1
            failures.append({"source": f"batch:{bi.slug}", "error": (bi.error_message or "Batch item failed")[:180]})

    wf_duration_ms = 0.0
    for wf in wfs:
        try:
            for st in json.loads(wf.steps_json or "[]"):
                wf_duration_ms += float(st.get("duration_ms") or 0.0)
        except Exception:
            pass

    storage_bytes = sum(int(a.file_size_bytes or 0) for a in assets) + total_export_bytes
    daily_series = [{"date": k, **v} for k, v in sorted(daily_buckets.items())]

    return APIResponse(
        data={
            "workspace_id": workspace_id,
            "project_id": project_id,
            "window_days": days,
            "summary": {
                "projects_created": len(projs),
                "brands_created": len(brands),
                "assets_imported": len(assets),
                "designs_created": len(scenes),
                "campaigns_executed": len(camps),
                "workflows_executed": len(wfs),
                "batch_jobs_run": len(batches),
                "successful_renders": len(exports) + succeeded_jobs,
                "failed_renders": failed_jobs,
                "ai_requests_total": sum(ai_requests_by_mode.values()),
                "production_duration_sec": round(wf_duration_ms / 1000.0, 2),
                "storage_bytes": storage_bytes,
                "storage_mb": round(storage_bytes / (1024 * 1024), 3),
            },
            "export_formats": format_breakdown,
            "ai_requests_by_mode": ai_requests_by_mode,
            "daily_activity": daily_series,
            "failures": failures[:25],
            "integrity_note": "Computed strictly from persisted PostgreSQL/SQLite Creator Engine tables; zero external social telemetry simulated.",
        }
    )


@usage_router.get("/analytics/export", summary="Download CSV Productivity Report From Real Database Metrics")
async def export_creator_analytics_csv(
    workspace_id: str,
    project_id: Optional[str] = None,
    days: int = Query(default=30, ge=1, le=365),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    import csv
    import io

    res = await get_creator_analytics(workspace_id=workspace_id, project_id=project_id, days=days, user=user, db=db)
    summary = res.data["summary"]
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["metric", "value"])
    from engines.security.guards import sanitize_csv_cell
    for k, v in summary.items():
        writer.writerow([sanitize_csv_cell(k), sanitize_csv_cell(v)])
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="creator_analytics_report.csv"'},
    )


@notifications_router.get("/", response_model=APIResponse[List[NotificationResponse]], summary="List In-App Notifications")
async def list_notifications(
    workspace_id: Optional[str] = None,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    conditions = [Notification.user_id == user.user_id]
    if workspace_id:
        await get_user_workspace_role(workspace_id, user, db)
        conditions.append(Notification.workspace_id == workspace_id)

    stmt = select(Notification).where(and_(*conditions)).order_by(desc(Notification.created_at)).limit(50)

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


@notifications_router.post("/{notification_id}/read", response_model=APIResponse[NotificationResponse], summary="Mark Notification as Read")
async def mark_notification_read(
    notification_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Notification).where(Notification.id == notification_id)
    notif = (await db.execute(stmt)).scalars().first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found.")

    if notif.user_id != user.user_id:
        raise HTTPException(status_code=403, detail="Access forbidden: notification belongs to another user.")

    if notif.workspace_id:
        await get_user_workspace_role(notif.workspace_id, user, db)

    notif.is_read = True
    await db.commit()
    await db.refresh(notif)

    return APIResponse(
        data=NotificationResponse(
            id=notif.id,
            user_id=notif.user_id,
            workspace_id=notif.workspace_id,
            title=notif.title,
            message=notif.message,
            notification_type=notif.notification_type,
            is_read=notif.is_read,
            created_at=notif.created_at,
        ),
        message="Notification marked as read.",
    )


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
