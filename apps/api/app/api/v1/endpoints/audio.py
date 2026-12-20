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
    highpass_hz: int = Field(default=0, ge=0, le=2000)
    lowpass_hz: int = Field(default=0, ge=0, le=20000)
    eq_warmth_db: float = Field(default=0.0, ge=-12.0, le=12.0)
    eq_presence_db: float = Field(default=0.0, ge=-12.0, le=12.0)
    compress: bool = False
    normalize: bool = False
    fade_in_sec: float = Field(default=0.0, ge=0.0, le=30.0)
    fade_out_sec: float = Field(default=0.0, ge=0.0, le=30.0)
    preset_id: Optional[str] = None


class AudioCatalogImportRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None


class AudioMixRequest(BaseModel):
    workspace_id: str
    primary_asset_id: str
    background_asset_id: str
    primary_volume: float = Field(default=1.0, ge=0.0, le=3.0)
    background_volume: float = Field(default=0.25, ge=0.0, le=3.0)
    save_to_assets: bool = True


class LocalTtsRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    text: str = Field(..., min_length=1, max_length=4000)
    voice_name: Optional[str] = None
    rate: int = Field(default=0, ge=-10, le=10)
    volume: int = Field(default=100, ge=1, le=100)
    output_name: Optional[str] = None
    save_to_assets: bool = True


class AudioTranscribeRequest(BaseModel):
    workspace_id: str
    media_asset_id: str
    language: Optional[str] = None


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
        from engines.media.audio_library import AUDIO_PRODUCTION_PRESETS

        hp = req.highpass_hz
        lp = req.lowpass_hz
        warmth = req.eq_warmth_db
        presence = req.eq_presence_db
        comp = req.compress
        norm = req.normalize
        gain = req.gain_db
        if req.preset_id:
            preset = next((p for p in AUDIO_PRODUCTION_PRESETS if p["id"] == req.preset_id), None)
            if preset:
                pr = preset["params"]
                hp = hp or int(pr.get("highpass_hz", 0))
                lp = lp or int(pr.get("lowpass_hz", 0))
                warmth = warmth if abs(warmth) > 0.05 else float(pr.get("eq_warmth_db", 0.0))
                presence = presence if abs(presence) > 0.05 else float(pr.get("eq_presence_db", 0.0))
                comp = comp or bool(pr.get("compress", False))
                norm = norm or bool(pr.get("normalize", False))
                gain = gain if abs(gain) > 0.05 else float(pr.get("gain_db", 0.0))

        meta = await process_audio_wav(
            src_path,
            out_path,
            trim_start=req.trim_start,
            trim_end=req.trim_end,
            gain_db=gain,
            highpass_hz=hp,
            lowpass_hz=lp,
            eq_warmth_db=warmth,
            eq_presence_db=presence,
            compress=comp,
            normalize=norm,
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
                mime_type="audio/wav",
                media_type="audio",
                duration_seconds=meta.get("duration_seconds", 0.0),
                source_type="generated_audio_mix",
                rights_confirmed=True,
            )
        )
    await db.commit()
    return APIResponse(
        data={
            "export_id": exp_id,
            "asset_id": saved_asset_id,
            "file_name": out_name,
            "download_url": f"/api/v1/audio/exports/{exp_id}/download",
            **meta,
        },
        message="Mixed stereo WAV exported cleanly.",
    )


@router.get("/tts-local/voices", response_model=APIResponse[Dict[str, Any]], summary="List Installed Offline Windows SAPI5 Voices")
async def get_local_tts_voices_endpoint(
    user: AuthenticatedUser = Depends(get_current_user),
):
    from engines.intelligence.local_tts import list_local_tts_voices

    try:
        voices = await list_local_tts_voices()
    except Exception:
        voices = []
    return APIResponse(
        data={
            "available": len(voices) > 0,
            "engine": "windows_sapi",
            "voices": voices,
        }
    )


@router.post("/tts-local", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Synthesize Real Offline Voiceover WAV via Windows SAPI5")
async def synthesize_local_tts_endpoint(
    req: LocalTtsRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.core.storage_security import sanitize_filename
    from engines.intelligence.local_tts import synthesize_local_tts_wav

    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    out_dir = resolve_safe_storage_path(settings.STORAGE_EXPORTS, os.path.join(req.workspace_id, "audio"))
    os.makedirs(out_dir, exist_ok=True)
    stem = sanitize_filename(req.output_name or "voiceover", default="voiceover")[:36]
    out_name = f"{stem}_{uuid.uuid4().hex[:6]}.wav"
    out_path = resolve_safe_storage_path(out_dir, out_name)

    try:
        meta = await synthesize_local_tts_wav(
            text=req.text,
            output_wav_path=out_path,
            voice_name=req.voice_name,
            rate=req.rate,
            volume=req.volume,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Offline local TTS failed: {exc}") from exc

    exp_id = str(uuid.uuid4())
    proj_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)
    db.add(
        Export(
            id=exp_id,
            workspace_id=req.workspace_id,
            project_id=proj_id,
            file_name=out_name,
            file_path=out_path.replace("\\", "/"),
            file_size_bytes=meta["file_size_bytes"],
            target_platform="voiceover_local_tts_wav",
            download_url=f"/api/v1/audio/exports/{exp_id}/download",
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
                mime_type="audio/wav",
                media_type="audio",
                duration_seconds=meta.get("duration_seconds", 0.0),
                source_type="generated_voiceover",
                rights_confirmed=True,
            )
        )
    await db.commit()
    return APIResponse(
        data={
            "export_id": exp_id,
            "asset_id": saved_asset_id,
            "file_name": out_name,
            "download_url": f"/api/v1/audio/exports/{exp_id}/download",
            **meta,
        },
        message="Local offline voiceover WAV generated cleanly.",
    )


@router.post("/transcribe", response_model=APIResponse[Dict[str, Any]], summary="Transcribe Audio or Video Asset via Offline Faster-Whisper")
async def transcribe_media_asset_endpoint(
    req: AudioTranscribeRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from engines.captions.ass_generator import segments_to_ass, segments_to_srt
    from engines.transcription import TranscriptionEngine

    await get_user_workspace_role(req.workspace_id, user, db)
    asset = (await db.execute(select(MediaAsset).where(MediaAsset.id == req.media_asset_id))).scalar_one_or_none()
    if not asset or asset.workspace_id != req.workspace_id:
        raise HTTPException(status_code=404, detail="Media asset not found in workspace.")

    src_path = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, asset.file_path)
    if not os.path.isfile(src_path):
        raise HTTPException(status_code=404, detail="Media file missing on disk.")

    eng = TranscriptionEngine()
    diag = eng.diagnostics()
    if not diag.get("offline_ready"):
        raise HTTPException(
            status_code=503,
            detail="Offline Faster-Whisper weights unavailable in cache; transcription failed closed.",
        )
    try:
        t_res = await eng.transcribe_video(
            video_path=src_path,
            language=req.language,
            max_duration=float(asset.duration_seconds or 3600.0),
            word_timestamps=True,
        )
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Transcription failed: {exc}") from exc

    segments = t_res.get("segments") or []
    return APIResponse(
        data={
            "media_asset_id": asset.id,
            "language": t_res.get("language") or "en",
            "duration_seconds": t_res.get("duration") or asset.duration_seconds,
            "model_used": t_res.get("model_used") or diag.get("cached_models"),
            "segments": segments,
            "srt": segments_to_srt(segments),
            "ass": segments_to_ass(segments),
        },
        message="Audio transcribed cleanly with offline Faster-Whisper.",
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


@router.get("/catalog", response_model=APIResponse[Dict[str, Any]], summary="List Categorized Built-In Audio Stems & Production Presets")
async def list_audio_catalog_endpoint(
    category: str = "all",
    q: str = "",
):
    from engines.media.audio_library import list_audio_resources

    return APIResponse(data=list_audio_resources(category=category, query=q))


@router.get("/presets", response_model=APIResponse[Any], summary="List FFmpeg Audio Production Mastering Presets")
async def list_audio_presets_endpoint():
    from engines.media.audio_library import AUDIO_PRODUCTION_PRESETS

    return APIResponse(data=AUDIO_PRODUCTION_PRESETS)


@router.get("/catalog/{audio_id}/preview", summary="Stream Deterministically Generated CC0 WAV Audio Stem Preview")
async def preview_audio_catalog_endpoint(audio_id: str):
    import tempfile
    from fastapi.responses import Response
    from engines.media.audio_library import get_audio_resource, materialize_audio_resource

    try:
        get_audio_resource(audio_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    with tempfile.TemporaryDirectory(prefix="ce_aud_prev_") as tmp_dir:
        wav_path = materialize_audio_resource(audio_id, tmp_dir)
        return Response(content=wav_path.read_bytes(), media_type="audio/wav")


@router.post("/catalog/{audio_id}/import", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Import Built-In Audio Resource into Workspace Media Assets")
async def import_audio_catalog_endpoint(
    audio_id: str,
    req: AudioCatalogImportRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from engines.media.audio_library import get_audio_resource, materialize_audio_resource
    from engines.media.library_state import record_license_entry, record_recent_item

    try:
        item = get_audio_resource(audio_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    out_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, os.path.join(req.workspace_id, "audio_library"))
    os.makedirs(out_dir, exist_ok=True)
    wav_path = materialize_audio_resource(audio_id, out_dir)
    meta = probe_wav_metadata(str(wav_path))

    asset_id = str(uuid.uuid4())
    proj_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)
    db.add(
        MediaAsset(
            id=asset_id,
            workspace_id=req.workspace_id,
            project_id=proj_id,
            uploaded_by_id=user.user_id,
            file_name=wav_path.name,
            file_path=str(wav_path).replace("\\", "/"),
            file_size_bytes=meta["file_size_bytes"],
            mime_type="audio/wav",
            media_type="audio",
            duration_seconds=meta["duration_seconds"],
            source_type="audio_catalog",
            status="ready",
            rights_confirmed=True,
        )
    )
    await db.commit()

    record_license_entry(
        req.workspace_id,
        {
            "asset_id": asset_id,
            "title": item["title"],
            "kind": f"audio/{item['category']}",
            "source": item["source"],
            "license": item["license"],
            "author": item["author"],
            "commercial_use": True,
        },
    )
    record_recent_item(
        req.workspace_id,
        {
            "id": item["id"],
            "itemType": "audio",
            "title": item["title"],
            "category": item["category"],
            "previewUrl": item["preview_url"],
            "license": item["license"],
        },
    )

    return APIResponse(
        data={
            "id": asset_id,
            "audio_id": item["id"],
            "file_name": wav_path.name,
            "mime_type": "audio/wav",
            "stream_url": f"/api/v1/media/{asset_id}/stream",
            "license": item["license"],
            "author": item["author"],
            **meta,
        },
        message=f"Imported audio resource '{item['title']}'.",
    )
