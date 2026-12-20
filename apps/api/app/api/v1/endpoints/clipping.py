import os
import re
import json
import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, Field

from app.config.settings import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user, AuthenticatedUser, get_user_workspace_role
from app.core.storage_security import resolve_safe_storage_path
from app.models.projects import MediaAsset
from app.models.ai import ProcessingJob, Transcript, TranscriptSegment, ClipCandidate, Clip
from apps.worker.jobs.job_types import JobType, JobStatus
from engines.intelligence.providers.ollama_provider import OllamaProvider

router = APIRouter(prefix="/clipping", tags=["AI Clipping & Highlight Intelligence"])


async def _resolve_candidate_context(db: AsyncSession, candidate_id: str):
    cand = (await db.execute(select(ClipCandidate).where(ClipCandidate.id == candidate_id))).scalars().first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")

    asset = None
    if cand.media_asset_id:
        asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == cand.media_asset_id))).scalars().first()

    ws_id = cand.workspace_id or (asset.workspace_id if asset else None)
    if not ws_id:
        raise HTTPException(status_code=403, detail="Candidate workspace ownership could not be verified.")
    return cand, asset, ws_id

# Schemas
class StartClippingRequest(BaseModel):
    media_asset_id: str
    workspace_id: Optional[str] = None
    language: Optional[str] = "en"
    max_clips: int = Field(default=5, ge=1, le=20)
    target_platform: str = Field(default="tiktok")
    min_clip_duration: float = Field(default=15.0, ge=5.0)
    max_clip_duration: float = Field(default=60.0, le=180.0)

class UpdateSegmentRequest(BaseModel):
    text: str

class UpdateCandidateRequest(BaseModel):
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    title: Optional[str] = None
    hook_text: Optional[str] = None
    status: Optional[str] = None

@router.get("/ollama/status")
async def get_ollama_status(
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Checks the status of the local Ollama LLM service."""
    provider = OllamaProvider()
    status_info = await provider.check_availability()
    return status_info

@router.post("/analyze", status_code=status.HTTP_202_ACCEPTED)
async def start_ai_clipping_analysis(
    req: StartClippingRequest,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """
    Submits an asynchronous AI Clipping Pipeline job:
    Speech Transcription -> Scene Detection -> Silence Analysis -> Highlight Scoring -> Preview Rendering.
    """
    stmt = select(MediaAsset).where(MediaAsset.id == req.media_asset_id)
    asset = (await db.execute(stmt)).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")

    if req.workspace_id and req.workspace_id != asset.workspace_id:
        raise HTTPException(status_code=403, detail="Workspace mismatch for target media asset.")

    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to analyze media.")

    ws_id = asset.workspace_id

    payload = {
        "media_asset_id": asset.id,
        "workspace_id": ws_id,
        "language": req.language,
        "max_clips": req.max_clips,
        "target_platform": req.target_platform,
        "min_clip_duration": req.min_clip_duration,
        "max_clip_duration": req.max_clip_duration
    }

    job = ProcessingJob(
        id=str(uuid.uuid4()),
        workspace_id=ws_id,
        project_id=asset.project_id,
        media_asset_id=asset.id,
        job_type=JobType.AI_CLIPPING_PIPELINE,
        status=JobStatus.QUEUED,
        progress_percentage=0,
        current_stage="Queued for AI Clipping Pipeline",
        payload_json=json.dumps(payload)
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    return {
        "job_id": job.id,
        "status": job.status,
        "message": "AI clipping pipeline queued successfully."
    }

@router.get("/status/{job_id}")
async def get_clipping_job_status(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Checks the progress and output of an active AI clipping job."""
    stmt = select(ProcessingJob).where(ProcessingJob.id == job_id)
    job = (await db.execute(stmt)).scalars().first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    await get_user_workspace_role(job.workspace_id, user, db)

    result = {}
    if job.result_json:
        try:
            result = json.loads(job.result_json)
        except Exception:
            pass

    return {
        "id": job.id,
        "job_type": job.job_type,
        "status": job.status,
        "progress_percentage": job.progress_percentage,
        "current_stage": job.current_stage,
        "error_message": job.error_message,
        "result": result
    }

@router.get("/transcript/{media_asset_id}")
async def get_media_transcript(
    media_asset_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Retrieves the full timestamped transcript and segments for a media asset."""
    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == media_asset_id))).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")
    await get_user_workspace_role(asset.workspace_id, user, db)

    stmt = select(Transcript).where(Transcript.media_asset_id == media_asset_id)
    trans = (await db.execute(stmt)).scalars().first()
    if not trans:
        raise HTTPException(status_code=404, detail="No transcript found for this media asset.")

    seg_stmt = select(TranscriptSegment).where(TranscriptSegment.transcript_id == trans.id).order_by(TranscriptSegment.start_time.asc())
    segments = (await db.execute(seg_stmt)).scalars().all()

    formatted_segs = []
    for s in segments:
        words = []
        if s.words_json:
            try:
                words = json.loads(s.words_json)
            except Exception:
                pass
        formatted_segs.append({
            "id": s.id,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "text": s.text,
            "confidence": s.confidence,
            "is_user_edited": s.is_user_edited,
            "words": words
        })

    return {
        "id": trans.id,
        "language": trans.language,
        "model_size": trans.model_size,
        "word_count": trans.word_count,
        "full_text": trans.full_text,
        "status": trans.status,
        "segments": formatted_segs
    }

@router.put("/transcript/segments/{segment_id}")
async def update_transcript_segment(
    segment_id: str,
    req: UpdateSegmentRequest,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Updates user-edited transcript text without modifying the source audio."""
    stmt = select(TranscriptSegment).where(TranscriptSegment.id == segment_id)
    seg = (await db.execute(stmt)).scalars().first()
    if not seg:
        raise HTTPException(status_code=404, detail="Transcript segment not found")

    trans = (await db.execute(select(Transcript).where(Transcript.id == seg.transcript_id))).scalars().first()
    ws_id = trans.workspace_id if trans else None
    if not ws_id and trans and trans.media_asset_id:
        a = (await db.execute(select(MediaAsset).where(MediaAsset.id == trans.media_asset_id))).scalars().first()
        ws_id = a.workspace_id if a else None
    if not ws_id:
        raise HTTPException(status_code=403, detail="Workspace ownership could not be verified.")

    role = await get_user_workspace_role(ws_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot edit transcripts.")

    seg.text = req.text.strip()
    seg.is_user_edited = True
    await db.commit()
    await db.refresh(seg)

    return {"status": "updated", "id": seg.id, "text": seg.text, "is_user_edited": True}

@router.get("/candidates/{media_asset_id}")
async def get_clip_candidates(
    media_asset_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Retrieves all AI-generated highlight clip candidates for review."""
    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == media_asset_id))).scalars().first()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found")
    await get_user_workspace_role(asset.workspace_id, user, db)

    stmt = select(ClipCandidate).where(
        ClipCandidate.media_asset_id == media_asset_id
    ).order_by(ClipCandidate.viral_score.desc())
    candidates = (await db.execute(stmt)).scalars().all()

    results = []
    for c in candidates:
        hashtags = []
        if c.suggested_hashtags:
            try:
                hashtags = json.loads(c.suggested_hashtags)
            except Exception:
                pass

        results.append({
            "id": c.id,
            "media_asset_id": c.media_asset_id,
            "title": c.title,
            "viral_score": c.viral_score,
            "start_time": c.start_time,
            "end_time": c.end_time,
            "duration_seconds": round(c.end_time - c.start_time, 2),
            "hook_text": c.hook_text,
            "topic_summary": c.topic_summary,
            "reasoning": c.reasoning,
            "suggested_hashtags": hashtags,
            "status": c.status,
            "has_preview": bool(c.preview_path and os.path.isfile(c.preview_path)),
            "created_at": c.created_at.isoformat() if c.created_at else None
        })

    return results

@router.put("/candidates/{candidate_id}")
async def update_clip_candidate(
    candidate_id: str,
    req: UpdateCandidateRequest,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Adjusts candidate start/end timestamps, title, or review status."""
    cand, _, ws_id = await _resolve_candidate_context(db, candidate_id)
    role = await get_user_workspace_role(ws_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to edit clip candidate.")

    if req.start_time is not None:
        cand.start_time = max(0.0, req.start_time)
    if req.end_time is not None:
        cand.end_time = max(cand.start_time + 1.0, req.end_time)
    if req.title:
        cand.title = req.title.strip()
    if req.hook_text:
        cand.hook_text = req.hook_text.strip()
    if req.status:
        cand.status = req.status

    await db.commit()
    await db.refresh(cand)

    return {
        "id": cand.id,
        "title": cand.title,
        "start_time": cand.start_time,
        "end_time": cand.end_time,
        "status": cand.status
    }

@router.post("/candidates/{candidate_id}/approve")
async def approve_candidate(
    candidate_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Approves a candidate clip and registers it as an approved Clip entity."""
    cand, asset, ws_id = await _resolve_candidate_context(db, candidate_id)
    role = await get_user_workspace_role(ws_id, user, db)
    if role not in ("owner", "admin", "editor", "reviewer"):
        raise HTTPException(status_code=403, detail="Viewers cannot approve clip candidates.")

    cand.status = "approved"
    resolved_project_id = cand.project_id or (asset.project_id if asset else None)

    # Also register in clips table with authoritative workspace & nullable project ID
    clip_id = str(uuid.uuid4())
    clip_record = Clip(
        id=clip_id,
        project_id=resolved_project_id,
        workspace_id=ws_id,
        title=cand.title or "Approved AI Highlight",
        description=cand.topic_summary,
        start_time=cand.start_time,
        end_time=cand.end_time,
        duration_seconds=round(cand.end_time - cand.start_time, 2),
        aspect_ratio="9:16",
        viral_score=cand.viral_score,
        status="approved",
        preview_url=f"/api/v1/clipping/candidates/{cand.id}/preview"
    )
    db.add(clip_record)

    await db.commit()
    return {"status": "approved", "clip_id": clip_id, "candidate_id": cand.id}

@router.post("/candidates/{candidate_id}/reject")
async def reject_candidate(
    candidate_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user)
):
    """Marks a candidate clip as rejected."""
    cand, _, ws_id = await _resolve_candidate_context(db, candidate_id)
    role = await get_user_workspace_role(ws_id, user, db)
    if role not in ("owner", "admin", "editor", "reviewer"):
        raise HTTPException(status_code=403, detail="Viewers cannot reject clip candidates.")

    cand.status = "rejected"
    await db.commit()
    return {"status": "rejected", "candidate_id": cand.id}

@router.get("/candidates/{candidate_id}/preview")
async def stream_candidate_preview(
    candidate_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    """Streams the rendered preview MP4 for a clip candidate with HTTP 206 Partial Content."""
    cand, _, ws_id = await _resolve_candidate_context(db, candidate_id)
    await get_user_workspace_role(ws_id, user, db)

    if not cand.preview_path:
        raise HTTPException(status_code=404, detail="Preview video clip not found or not rendered yet.")

    try:
        path = resolve_safe_storage_path(settings.STORAGE_PREVIEWS, cand.preview_path)
    except ValueError:
        raise HTTPException(status_code=403, detail="Access to preview file rejected.")

    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="Preview video clip not found or not rendered yet.")

    file_size = os.path.getsize(path)
    range_header = request.headers.get("range")

    if range_header:
        range_match = re.fullmatch(r"bytes=(\d+)-(\d*)", range_header.strip())
        if not range_match:
            raise HTTPException(
                status_code=416,
                detail="Requested Range Not Satisfiable",
                headers={"Content-Range": f"bytes */{file_size}"}
            )

        start = int(range_match.group(1))
        end = int(range_match.group(2)) if range_match.group(2) else file_size - 1

        if start >= file_size or end >= file_size or start > end:
            raise HTTPException(
                status_code=416,
                detail="Requested Range Not Satisfiable",
                headers={"Content-Range": f"bytes */{file_size}"}
            )

        chunk_size = (end - start) + 1

        def iter_range():
            with open(path, "rb") as f:
                f.seek(start)
                bytes_left = chunk_size
                while bytes_left > 0:
                    read_len = min(65536, bytes_left)
                    data = f.read(read_len)
                    if not data:
                        break
                    bytes_left -= len(data)
                    yield data

        return StreamingResponse(
            iter_range(),
            status_code=206,
            headers={
                "Content-Range": f"bytes {start}-{end}/{file_size}",
                "Accept-Ranges": "bytes",
                "Content-Length": str(chunk_size),
                "Content-Type": "video/mp4"
            }
        )

    def iter_full():
        with open(path, "rb") as f:
            while chunk := f.read(65536):
                yield chunk

    return StreamingResponse(
        iter_full(),
        status_code=200,
        headers={
            "Accept-Ranges": "bytes",
            "Content-Length": str(file_size),
            "Content-Type": "video/mp4"
        }
    )


class SyncClipInspectRequest(BaseModel):
    media_asset_id: str
    run_transcription: bool = True


class ClipBatchItem(BaseModel):
    title: str = "Clip"
    start_sec: float = Field(ge=0.0)
    end_sec: float = Field(gt=0.0)
    aspect_ratio: str = "9:16"
    overlay_text: Optional[str] = None


class BatchClipExportRequest(BaseModel):
    media_asset_id: str
    clips: List[ClipBatchItem] = Field(..., min_length=1, max_length=12)
    captions_srt: Optional[str] = None
    reframe_mode: str = "fit"  # fit | active
    burn_captions: bool = False
    caption_preset: str = "viral_karaoke"


@router.post("/inspect-scenes", summary="Inspect Video Duration, Scenes & Honest Transcription Readiness")
async def inspect_video_for_clipping(
    req: SyncClipInspectRequest,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    from engines.rendering.probe.prober import probe_media_file
    from engines.scene_analysis.detectors.scene_detector import detect_scenes
    from engines.transcription import TranscriptionEngine

    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == req.media_asset_id))).scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found.")
    await get_user_workspace_role(asset.workspace_id, user, db)
    safe_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    if not os.path.isfile(safe_path):
        raise HTTPException(status_code=404, detail="Media file missing on disk.")

    probed = await probe_media_file(safe_path)
    dur = float(probed.get("format", {}).get("duration") or asset.duration_seconds or 2.0)
    scenes = await detect_scenes(safe_path, max_duration=dur)

    # Real offline Faster-Whisper execution when cached weights are available; never fabricates transcripts
    transcript_status = "skipped"
    transcript_segments: List[Dict[str, Any]] = []
    transcript_note = "Transcription skipped."
    if req.run_transcription:
        try:
            eng = TranscriptionEngine()
            diag = eng.diagnostics() if hasattr(eng, "diagnostics") else {}
            if not diag.get("offline_ready"):
                transcript_status = "unavailable_offline"
                transcript_note = (
                    "Offline Faster-Whisper weights absent in cache; "
                    "manual subtitle editing remains active cleanly (never fakes transcripts)."
                )
            else:
                try:
                    t_res = await eng.transcribe_video(safe_path, max_duration=dur, word_timestamps=True)
                    raw_segs = t_res.get("segments") or []
                    transcript_segments = [
                        {
                            "start": float(s.get("start", 0.0)),
                            "end": float(s.get("end", 0.0)),
                            "text": str(s.get("text", "")).strip(),
                            "words": s.get("words") or [],
                        }
                        for s in raw_segs
                        if str(s.get("text", "")).strip()
                    ]
                    transcript_status = "ready"
                    transcript_note = (
                        f"Offline Faster-Whisper ({t_res.get('language', 'en')}, model={diag.get('cached_models')}) "
                        f"transcribed {len(transcript_segments)} segment(s)."
                    )
                except Exception as t_exc:
                    transcript_status = "unavailable_offline"
                    transcript_note = f"Transcription unavailable cleanly: {t_exc}"
        except Exception as exc:
            transcript_status = "unavailable_offline"
            transcript_note = f"Speech recognition unavailable cleanly: {exc}"

    return {
        "media_asset_id": asset.id,
        "file_name": asset.file_name,
        "duration_seconds": round(dur, 2),
        "scenes": scenes,
        "transcript_status": transcript_status,
        "transcript_note": transcript_note,
        "segments": transcript_segments,
    }


@router.post("/batch-export", status_code=status.HTTP_201_CREATED, summary="Slice Multiple Reframed Video Clips & Download Batch ZIP")
async def batch_export_sliced_clips(
    req: BatchClipExportRequest,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    import zipfile
    from app.core.storage_security import sanitize_filename
    from app.models.business import UsageEvent
    from app.models.editing import Export
    from engines.rendering.video_composer import compose_video_timeline

    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == req.media_asset_id))).scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found.")
    role = await get_user_workspace_role(asset.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(asset.workspace_id, "clips"))
    os.makedirs(out_dir, exist_ok=True)

    exported_files: List[Dict[str, Any]] = []
    batch_tag = uuid.uuid4().hex[:8]
    zip_name = f"clips_batch_{batch_tag}.zip"
    zip_path = resolve_safe_storage_path(out_dir, zip_name)

    from engines.captions.ass_generator import (
        parse_srt_to_segments,
        segments_to_ass,
        segments_to_srt,
        slice_segments_window,
    )

    parsed_segs = parse_srt_to_segments(req.captions_srt or "")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for idx, clip_item in enumerate(req.clips, start=1):
            if clip_item.end_sec <= clip_item.start_sec:
                raise HTTPException(status_code=422, detail=f"Clip '{clip_item.title}' end_sec must exceed start_sec.")
            safe_title = sanitize_filename(clip_item.title, default=f"clip_{idx}")[:36]
            clip_fname = f"{idx:02d}_{safe_title}_{clip_item.aspect_ratio.replace(':', 'x')}.webm"
            clip_out = resolve_safe_storage_path(out_dir, f"{batch_tag}_{clip_fname}")
            clip_sub_srt: Optional[str] = None
            if req.burn_captions and parsed_segs:
                window_segs = slice_segments_window(parsed_segs, clip_item.start_sec, clip_item.end_sec)
                if window_segs:
                    clip_sub_srt = segments_to_srt(window_segs)
            res = await compose_video_timeline(
                clips=[{"path": src_path, "start_sec": clip_item.start_sec, "end_sec": clip_item.end_sec}],
                output_path=clip_out,
                aspect_ratio=clip_item.aspect_ratio,
                overlay_text=clip_item.overlay_text,
                reframe_mode=req.reframe_mode,
                subtitle_srt=clip_sub_srt,
                caption_preset=req.caption_preset,
            )
            zf.write(clip_out, arcname=clip_fname)
            exported_files.append({
                "title": clip_item.title,
                "aspect_ratio": clip_item.aspect_ratio,
                "duration_sec": round(clip_item.end_sec - clip_item.start_sec, 2),
                "file_name": clip_fname,
                "file_size_bytes": res["file_size_bytes"],
                "reframe_mode": req.reframe_mode,
                "subtitles_burned": bool(clip_sub_srt),
            })
        if req.captions_srt and req.captions_srt.strip():
            zf.writestr("captions.srt", req.captions_srt.strip() + "\n")
            if parsed_segs:
                zf.writestr(
                    "captions.ass",
                    segments_to_ass(parsed_segs, preset=req.caption_preset),
                )

    from app.core.dependencies import resolve_workspace_project_id
    exp_id = str(uuid.uuid4())
    resolved_proj_id = await resolve_workspace_project_id(asset.workspace_id, asset.project_id, user.user_id, db)
    db.add(
        Export(
            id=exp_id,
            workspace_id=asset.workspace_id,
            project_id=resolved_proj_id,
            file_name=zip_name,
            file_path=zip_path.replace("\\", "/"),
            file_size_bytes=os.path.getsize(zip_path),
            target_platform="clipping_batch",
            download_url=f"/api/v1/clipping/batch-export/{exp_id}/download",
        )
    )
    db.add(UsageEvent(id=str(uuid.uuid4()), workspace_id=asset.workspace_id, event_type="clip_batch_export", quantity=float(len(exported_files)), unit="clips"))
    await db.commit()

    return {
        "export_id": exp_id,
        "zip_name": zip_name,
        "zip_size_bytes": os.path.getsize(zip_path),
        "clips_count": len(exported_files),
        "clips": exported_files,
        "download_url": f"/api/v1/clipping/batch-export/{exp_id}/download",
    }


@router.get("/batch-export/{export_id}/download", summary="Download Batch Clip Export ZIP")
async def download_clip_batch_zip(
    export_id: str,
    db: AsyncSession = Depends(get_db),
    user: AuthenticatedUser = Depends(get_current_user),
):
    from fastapi.responses import FileResponse
    from app.models.editing import Export

    exp = (await db.execute(select(Export).where(Export.id == export_id))).scalar_one_or_none()
    if not exp:
        raise HTTPException(status_code=404, detail="Clip batch archive not found.")
    await get_user_workspace_role(exp.workspace_id, user, db)
    safe_path = resolve_safe_storage_path(settings.STORAGE_EXPORTS, exp.file_path)
    if not os.path.isfile(safe_path):
        raise HTTPException(status_code=404, detail="Clip archive missing from disk.")
    return FileResponse(safe_path, media_type="application/zip", filename=exp.file_name)
