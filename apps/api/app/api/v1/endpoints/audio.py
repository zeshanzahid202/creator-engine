"""
Creator Engine — Audio Studio Processing & WAV Export Endpoints (`/api/v1/audio`)
"""

import os
import uuid
from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import select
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
from app.models.editing import Export
from app.models.projects import MediaAsset
from app.schemas.common import APIResponse
from engines.rendering.audio.audio_processor import (
    extract_audio_wav,
    extract_wav_waveform_peaks,
    mix_audio_wav,
    process_audio_wav,
)

router = APIRouter()


class AudioProcessRequest(BaseModel):
    workspace_id: str
    media_asset_id: str
    trim_start: float = Field(default=0.0, ge=0.0)
    trim_end: Optional[float] = None
    gain_db: float = Field(default=0.0, ge=-30.0, le=24.0)
    highpass_hz: int = Field(default=0, ge=0, le=1000)
    normalize: bool = False
    fade_in_sec: float = Field(default=0.0, ge=0.0, le=30.0)
    fade_out_sec: float = Field(default=0.0, ge=0.0, le=30.0)


class AudioMixRequest(BaseModel):
    workspace_id: str
    primary_asset_id: str
    background_asset_id: str
    primary_volume: float = Field(default=1.0, ge=0.0, le=3.0)
    background_volume: float = Field(default=0.25, ge=0.0, le=3.0)


@router.post("/extract-wav", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Extract WAV Audio Stream from Workspace Media Asset")
async def extract_wav_endpoint(
    workspace_id: str,
    media_asset_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == media_asset_id))).scalar_one_or_none()
    if not asset or asset.workspace_id != workspace_id:
        raise HTTPException(status_code=404, detail="Media asset not found in workspace.")

    src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(workspace_id, "audio"))
    os.makedirs(out_dir, exist_ok=True)
    out_name = f"extracted_{asset.id[:8]}_{uuid.uuid4().hex[:6]}.wav"
    out_path = resolve_safe_storage_path(out_dir, out_name)

    try:
        meta = await extract_audio_wav(src_path, out_path)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Audio extraction failed: {exc}") from exc

    exp_id = str(uuid.uuid4())
    proj_id = await resolve_workspace_project_id(workspace_id, asset.project_id, user.user_id, db)
    db.add(
        Export(
            id=exp_id,
            workspace_id=workspace_id,
            project_id=proj_id,
            file_name=out_name,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=meta["file_size_bytes"],
            target_platform="audio_wav",
            download_url=f"/api/v1/audio/exports/{exp_id}/download",
        )
    )
    await db.commit()
    return APIResponse(
        data={
            "export_id": exp_id,
            "file_name": out_name,
            "download_url": f"/api/v1/audio/exports/{exp_id}/download",
            **meta,
        },
        message="Extracted PCM 16-bit WAV cleanly.",
    )


@router.post("/process-wav", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Trim, Gain, Denoise & Export Audio Track to WAV")
async def process_wav_endpoint(
    req: AudioProcessRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == req.media_asset_id))).scalar_one_or_none()
    if not asset or asset.workspace_id != req.workspace_id:
        raise HTTPException(status_code=404, detail="Audio/media asset not found in workspace.")

    src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(req.workspace_id, "audio"))
    os.makedirs(out_dir, exist_ok=True)
    out_name = f"master_{asset.id[:8]}_{uuid.uuid4().hex[:6]}.wav"
    out_path = resolve_safe_storage_path(out_dir, out_name)

    try:
        meta = await process_audio_wav(
            src_path,
            out_path,
            trim_start=req.trim_start,
            trim_end=req.trim_end,
            gain_db=req.gain_db,
            highpass_hz=req.highpass_hz,
            normalize=req.normalize,
            fade_in_sec=req.fade_in_sec,
            fade_out_sec=req.fade_out_sec,
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Audio processing failed: {exc}") from exc

    exp_id = str(uuid.uuid4())
    proj_id = await resolve_workspace_project_id(req.workspace_id, asset.project_id, user.user_id, db)
    db.add(
        Export(
            id=exp_id,
            workspace_id=req.workspace_id,
            project_id=proj_id,
            file_name=out_name,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=meta["file_size_bytes"],
            target_platform="audio_wav",
            download_url=f"/api/v1/audio/exports/{exp_id}/download",
        )
    )
    await db.commit()
    return APIResponse(
        data={
            "export_id": exp_id,
            "file_name": out_name,
            "download_url": f"/api/v1/audio/exports/{exp_id}/download",
            **meta,
        },
        message="Processed and exported WAV audio cleanly.",
    )


@router.post("/mix-wav", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Mix Primary and Background Audio Tracks to WAV")
async def mix_wav_endpoint(
    req: AudioMixRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    primary = (await db.execute(select(MediaAsset).where(MediaAsset.id == req.primary_asset_id))).scalar_one_or_none()
    background = (await db.execute(select(MediaAsset).where(MediaAsset.id == req.background_asset_id))).scalar_one_or_none()
    if not primary or primary.workspace_id != req.workspace_id:
        raise HTTPException(status_code=404, detail="Primary audio asset not found in workspace.")
    if not background or background.workspace_id != req.workspace_id:
        raise HTTPException(status_code=404, detail="Background audio asset not found in workspace.")

    p_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, primary.file_path)
    b_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, background.file_path)
    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(req.workspace_id, "audio"))
    os.makedirs(out_dir, exist_ok=True)
    out_name = f"mix_{uuid.uuid4().hex[:8]}.wav"
    out_path = resolve_safe_storage_path(out_dir, out_name)

    try:
        meta = await mix_audio_wav(
            p_path,
            b_path,
            out_path,
            primary_volume=req.primary_volume,
            secondary_volume=req.background_volume,
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Audio mixing failed: {exc}") from exc

    exp_id = str(uuid.uuid4())
    proj_id = await resolve_workspace_project_id(req.workspace_id, primary.project_id, user.user_id, db)
    db.add(
        Export(
            id=exp_id,
            workspace_id=req.workspace_id,
            project_id=proj_id,
            file_name=out_name,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=meta["file_size_bytes"],
            target_platform="audio_mix_wav",
            download_url=f"/api/v1/audio/exports/{exp_id}/download",
        )
    )
    await db.commit()
    return APIResponse(
        data={
            "export_id": exp_id,
            "file_name": out_name,
            "download_url": f"/api/v1/audio/exports/{exp_id}/download",
            **meta,
        },
        message="Mixed stereo WAV exported cleanly.",
    )


@router.get("/exports/{export_id}/download", summary="Download Processed WAV Export")
async def download_audio_export(
    export_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    exp = (await db.execute(select(Export).where(Export.id == export_id))).scalar_one_or_none()
    if not exp:
        raise HTTPException(status_code=404, detail="Audio export not found.")
    await get_user_workspace_role(exp.workspace_id, user, db)
    safe_path = resolve_safe_storage_path(settings.STORAGE_EXPORTS, exp.file_path)
    if not os.path.isfile(safe_path):
        raise HTTPException(status_code=404, detail="WAV file missing on disk.")
    return FileResponse(safe_path, media_type="audio/wav", filename=exp.file_name)


@router.get("/waveform/{media_asset_id}", response_model=APIResponse[Dict[str, Any]], summary="Compute Real Waveform Peak Envelope")
async def get_audio_waveform(
    media_asset_id: str,
    bins: int = 120,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == media_asset_id))).scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found.")
    await get_user_workspace_role(asset.workspace_id, user, db)
    src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    if not os.path.isfile(src_path):
        raise HTTPException(status_code=404, detail="Media file missing on disk.")

    if src_path.lower().endswith(".wav"):
        peaks = extract_wav_waveform_peaks(src_path, bins=bins)
        return APIResponse(data={"media_asset_id": asset.id, "file_name": asset.file_name, **peaks})

    import tempfile
    with tempfile.TemporaryDirectory(prefix="ce_wf_") as tmp_dir:
        tmp_wav = os.path.join(tmp_dir, "waveform.wav")
        try:
            await extract_audio_wav(src_path, tmp_wav, sample_rate=16000, channels=1)
            peaks = extract_wav_waveform_peaks(tmp_wav, bins=bins)
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Waveform analysis failed: {exc}") from exc
    return APIResponse(data={"media_asset_id": asset.id, "file_name": asset.file_name, **peaks})


@router.get("/stream/{media_asset_id}", summary="Stream Authenticated Workspace Audio/Media for WaveSurfer Playback")
async def stream_media_asset_for_audio(
    media_asset_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from fastapi.responses import Response
    import tempfile

    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == media_asset_id))).scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Media asset not found.")
    await get_user_workspace_role(asset.workspace_id, user, db)
    src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    if not os.path.isfile(src_path):
        raise HTTPException(status_code=404, detail="Media file missing on disk.")

    if src_path.lower().endswith((".wav", ".mp3", ".ogg")):
        return FileResponse(src_path, media_type=asset.mime_type or "application/octet-stream", filename=asset.file_name)

    with tempfile.TemporaryDirectory(prefix="ce_ws_") as tmp_dir:
        tmp_wav = os.path.join(tmp_dir, "stream.wav")
        try:
            await extract_audio_wav(src_path, tmp_wav, sample_rate=22050, channels=1)
            with open(tmp_wav, "rb") as fh:
                data = fh.read()
            return Response(content=data, media_type="audio/wav")
        except Exception:
            return FileResponse(src_path, media_type=asset.mime_type or "application/octet-stream", filename=asset.file_name)
