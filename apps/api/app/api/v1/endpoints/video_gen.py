"""
Creator Engine — AI Video Generation Provider Infrastructure Endpoints (`/api/v1/video-gen`)
Supports provider readiness probe, model listing, fail-closed job submission & cancellation.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.schemas.common import APIResponse
from engines.intelligence.video_gen_registry import (
    cancel_video_gen_job,
    get_video_gen_provider_status,
    list_video_gen_jobs,
    submit_video_generation_job,
)

router = APIRouter()


class VideoGenSubmitRequest(BaseModel):
    workspace_id: str
    provider: str = "comfyui_local"
    mode: str = "text_to_video"
    prompt: str = Field(..., min_length=4, max_length=800)
    aspect_ratio: str = "16:9"
    duration_seconds: int = Field(default=5, ge=2, le=15)
    model: Optional[str] = None
    source_image_asset_id: Optional[str] = None


@router.get("/providers/status", response_model=APIResponse[Dict[str, Any]], summary="Inspect Live AI Video Generation Providers")
async def video_gen_status(user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    return APIResponse(data=await get_video_gen_provider_status())


@router.get("/jobs", response_model=APIResponse[List[Dict[str, Any]]], summary="List Workspace AI Video Jobs")
async def list_jobs(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=list_video_gen_jobs(workspace_id))


@router.post("/jobs", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_202_ACCEPTED, summary="Submit AI Video Generation Job (Fail-Closed When Unconfigured)")
async def create_job(
    req: VideoGenSubmitRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    try:
        job = await submit_video_generation_job(
            workspace_id=req.workspace_id,
            provider=req.provider,
            mode=req.mode,
            prompt=req.prompt,
            aspect_ratio=req.aspect_ratio,
            duration_seconds=req.duration_seconds,
            model=req.model,
            source_image_asset_id=req.source_image_asset_id,
        )
        return APIResponse(data=job, message="AI video generation job queued.")
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/jobs/{job_id}/cancel", response_model=APIResponse[Dict[str, Any]], summary="Cancel Queued AI Video Job")
async def cancel_job(
    job_id: str,
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    try:
        return APIResponse(data=cancel_video_gen_job(job_id, workspace_id))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
