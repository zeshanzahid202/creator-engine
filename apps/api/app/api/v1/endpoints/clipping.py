import os
import json
import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.dependencies import get_current_user, AuthenticatedUser
from app.models.projects import MediaAsset
from app.models.ai import ProcessingJob, Transcript, TranscriptSegment, ClipCandidate, Clip
from apps.worker.jobs.job_types import JobType, JobStatus
from engines.intelligence.providers.ollama_provider import OllamaProvider

router = APIRouter(prefix="/clipping", tags=["AI Clipping & Highlight Intelligence"])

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

    ws_id = req.workspace_id or asset.workspace_id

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
    stmt = select(ClipCandidate).where(ClipCandidate.id == candidate_id)
    cand = (await db.execute(stmt)).scalars().first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")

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
    stmt = select(ClipCandidate).where(ClipCandidate.id == candidate_id)
    cand = (await db.execute(stmt)).scalars().first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")

    cand.status = "approved"

    # Also register in clips table
    clip_id = str(uuid.uuid4())
    clip_record = Clip(
        id=clip_id,
        project_id=cand.project_id or cand.media_asset_id,
        workspace_id=cand.workspace_id or "default",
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
    stmt = select(ClipCandidate).where(ClipCandidate.id == candidate_id)
    cand = (await db.execute(stmt)).scalars().first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")

    cand.status = "rejected"
    await db.commit()
    return {"status": "rejected", "candidate_id": cand.id}

@router.get("/candidates/{candidate_id}/preview")
async def stream_candidate_preview(
    candidate_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Streams the rendered preview MP4 for a clip candidate with HTTP 206 Partial Content."""
    stmt = select(ClipCandidate).where(ClipCandidate.id == candidate_id)
    cand = (await db.execute(stmt)).scalars().first()
    if not cand or not cand.preview_path or not os.path.isfile(cand.preview_path):
        raise HTTPException(status_code=404, detail="Preview video clip not found or not rendered yet.")

    path = cand.preview_path
    file_size = os.path.getsize(path)
    range_header = request.headers.get("range")

    if range_header:
        # Parse Range header: bytes=start-end
        bytes_prefix = "bytes="
        if not range_header.startswith(bytes_prefix):
            raise HTTPException(status_code=400, detail="Invalid Range header")

        parts = range_header[len(bytes_prefix):].split("-")
        start = int(parts[0]) if parts[0] else 0
        end = int(parts[1]) if len(parts) > 1 and parts[1] else file_size - 1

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
