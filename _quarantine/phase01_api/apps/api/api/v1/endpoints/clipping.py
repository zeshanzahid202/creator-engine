from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()

class ClipRequest(BaseModel):
    video_id: str
    target_platform: str = "tiktok" # tiktok, reels, shorts
    preferred_clip_length: str = "30-60s"
    clip_count: int = 5
    language: str = "en"
    caption_style: str = "viral_karaoke"

class ClipResponse(BaseModel):
    job_id: str
    status: str
    message: str

@router.post("/process", response_model=ClipResponse, summary="Submit AI Clipping Job")
async def create_clipping_job(req: ClipRequest):
    return {
        "job_id": f"clip-job-{req.video_id[:8]}",
        "status": "waiting",
        "message": "Phase 01 Mock Engine: Job received. Ready for worker scheduling in Phase 02."
    }

@router.get("/status/{job_id}", summary="Check Clip Job Status")
async def get_clip_job_status(job_id: str):
    return {
        "job_id": job_id,
        "status": "ready_for_review",
        "progress_percentage": 100,
        "clips_found": 3,
        "processing_stage": "completed"
    }
