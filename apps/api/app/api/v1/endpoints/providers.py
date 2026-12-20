"""
Creator Engine — External Provider Registry & Unified Asset Discovery API
Routes:
- `/api/v1/providers/*` (live discovery, encrypted vault credentials, policy toggles, real AI generation)
- `/api/v1/assets/external/*` (Openverse, Unsplash w/ download tracking, Pixabay w/ 24h cache, Iconify, Pexels locked)
"""

from __future__ import annotations

import asyncio
import os
import shutil
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.core.database import get_db
from app.core.dependencies import (
    AuthenticatedUser,
    get_current_user,
    get_user_workspace_role,
    resolve_workspace_project_id,
)
from app.core.storage_security import resolve_safe_storage_path, to_relative_storage_path
from app.models.projects import MediaAsset
from app.schemas.common import APIResponse
from engines.intelligence.external_providers import (
    PROVIDER_DEFINITIONS,
    active_request_registry,
    external_provider_registry,
)
from engines.media.external_assets import external_asset_service
from engines.security.guards import redact_secrets

providers_router = APIRouter()
external_assets_router = APIRouter()


class CredentialSaveRequest(BaseModel):
    workspace_id: str
    api_key: str = Field(..., min_length=1, max_length=512)


class ProviderSettingsRequest(BaseModel):
    workspace_id: str
    offline_mode: Optional[bool] = None
    free_only_mode: Optional[bool] = None
    ollama_base_url: Optional[str] = None
    active_ai_provider: Optional[str] = None
    ai_fallback_order: Optional[List[str]] = None
    selected_models: Optional[Dict[str, str]] = None


class LiveGenerateRequest(BaseModel):
    workspace_id: str
    prompt: str = Field(..., min_length=1, max_length=6000)
    system_prompt: str = "You are a concise creative strategist for Creator Engine."
    provider_id: Optional[str] = None
    model: Optional[str] = None
    temperature: float = Field(default=0.4, ge=0.0, le=1.5)
    max_tokens: int = Field(default=384, ge=16, le=2048)
    json_mode: bool = False
    required_capability: Optional[str] = None
    request_id: Optional[str] = None


class ElevenLabsTtsRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    voice_id: str = Field(..., min_length=4, max_length=64)
    text: str = Field(..., min_length=2, max_length=2500)
    model_id: Optional[str] = None


class ExternalImportRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    asset: Dict[str, Any]


class UnsplashDownloadTrackRequest(BaseModel):
    workspace_id: str
    download_location: str


@providers_router.get("/", response_model=APIResponse[Dict[str, Any]], summary="List Registered External & Local Providers")
async def list_external_providers(
    workspace_id: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if workspace_id:
        await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=await external_provider_registry.list_providers(probe_ollama=True, workspace_id=workspace_id))


@providers_router.post("/settings", response_model=APIResponse[Dict[str, Any]], summary="Update Offline, Free-Only, Fallback Order & Model Selection")
async def update_external_settings(
    req: ProviderSettingsRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    updates = {k: v for k, v in req.model_dump(exclude={"workspace_id"}).items() if v is not None}
    try:
        updated = external_provider_registry.vault.update_settings(updates, workspace_id=req.workspace_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return APIResponse(data={"settings": updated})


@providers_router.put("/{provider_id}/credential", response_model=APIResponse[Dict[str, Any]], summary="Save Provider API Key to Encrypted Local Vault")
async def save_credential(
    provider_id: str,
    req: CredentialSaveRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only workspace owners/admins may configure provider credentials.")
    spec = PROVIDER_DEFINITIONS.get(provider_id)
    if not spec:
        raise HTTPException(status_code=404, detail=f"Unknown provider '{provider_id}'.")
    if provider_id == "pexels":
        raise HTTPException(status_code=403, detail="Pexels is disabled until API access becomes available.")
    if not spec.env_var or provider_id == "ollama":
        raise HTTPException(status_code=400, detail=f"{spec.name} does not require an API key.")
    external_provider_registry.vault.set_secret(provider_id, req.api_key, workspace_id=req.workspace_id)
    refreshed = await external_provider_registry.test_provider(provider_id, workspace_id=req.workspace_id)
    return APIResponse(data=refreshed, message="Credential encrypted in local vault and probed live.")


@providers_router.delete("/{provider_id}/credential", response_model=APIResponse[Dict[str, Any]], summary="Remove Provider API Key from Encrypted Local Vault")
async def delete_credential(
    provider_id: str,
    workspace_id: str = Query(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only workspace owners/admins may remove provider credentials.")
    if provider_id not in PROVIDER_DEFINITIONS:
        raise HTTPException(status_code=404, detail=f"Unknown provider '{provider_id}'.")
    external_provider_registry.vault.delete_secret(provider_id, workspace_id=workspace_id)
    external_provider_registry.clear_probe(provider_id, workspace_id=workspace_id)
    data = await external_provider_registry.list_providers(probe_ollama=False, workspace_id=workspace_id)
    updated = next((p for p in data["providers"] if p["id"] == provider_id), None)
    return APIResponse(data=updated, message="Stored credential removed.")


@providers_router.post("/{provider_id}/test", response_model=APIResponse[Dict[str, Any]], summary="Probe Provider Connectivity & Live Model Discovery")
async def test_external_provider(
    provider_id: str,
    workspace_id: str = Query(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    try:
        res = await external_provider_registry.test_provider(provider_id, workspace_id=workspace_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return APIResponse(data=res)


@providers_router.get("/{provider_id}/models", response_model=APIResponse[Dict[str, Any]], summary="Discover Live Models with Verified Free-Tier Filtering")
async def discover_provider_models(
    provider_id: str,
    workspace_id: str = Query(...),
    free_only: Optional[bool] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    try:
        res = await external_provider_registry.discover_models(provider_id, free_only=free_only, workspace_id=workspace_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return APIResponse(data=res)


@providers_router.get("/usage", response_model=APIResponse[Dict[str, Any]], summary="Get Provider Usage Telemetry & Quota Snapshots")
async def get_provider_usage(
    workspace_id: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if workspace_id:
        await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=external_provider_registry.get_usage_summary(workspace_id=workspace_id, user_id=user.user_id))


@providers_router.post("/diagnostics", response_model=APIResponse[Dict[str, Any]], summary="Run Full 13-Provider Diagnostics")
async def run_all_provider_diagnostics(
    workspace_id: str = Query(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=await external_provider_registry.diagnose_all(workspace_id=workspace_id))


@providers_router.get("/requests/active", response_model=APIResponse[Dict[str, Any]], summary="List In-Flight Cancellable Requests")
async def list_active_requests(
    workspace_id: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if workspace_id:
        await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data={"active_requests": active_request_registry.active_ids(user_id=user.user_id, workspace_id=workspace_id)})


@providers_router.post("/requests/{request_id}/cancel", response_model=APIResponse[Dict[str, Any]], summary="Cancel an In-Flight AI/Provider Request")
async def cancel_active_request(
    request_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
):
    try:
        cancelled = active_request_registry.cancel(request_id, user_id=user.user_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    return APIResponse(data={"request_id": request_id, "cancelled": cancelled})


@providers_router.get("/google-fonts/live", response_model=APIResponse[Dict[str, Any]], summary="Search Google Fonts API (Fallback to TypeVault 65-Family Catalog)")
async def live_google_fonts_search(
    q: str = Query(default="", max_length=100),
    limit: int = Query(default=25, ge=1, le=100),
    workspace_id: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if workspace_id:
        await get_user_workspace_role(workspace_id, user, db)
    try:
        data = await external_provider_registry.fetch_google_fonts_live(query=q, limit=limit, workspace_id=workspace_id)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Google Fonts lookup failed: {redact_secrets(exc)}") from exc
    return APIResponse(data=data)


@providers_router.get("/elevenlabs/voices", response_model=APIResponse[Dict[str, Any]], summary="List Authenticated ElevenLabs Voices")
async def list_elevenlabs_voices_endpoint(
    workspace_id: str = Query(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    try:
        return APIResponse(data=await external_provider_registry.list_elevenlabs_voices(workspace_id=workspace_id))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=redact_secrets(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"ElevenLabs voice listing failed: {redact_secrets(exc)}") from exc


@providers_router.post("/elevenlabs/tts", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Synthesize ElevenLabs Voiceover Audio to Workspace")
async def synthesize_elevenlabs_endpoint(
    req: ElevenLabsTtsRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    proj_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)

    dest_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, req.workspace_id)
    os.makedirs(dest_dir, exist_ok=True)
    asset_id = str(uuid.uuid4())
    fname = f"voice_{asset_id[:8]}.mp3"
    dest_path = resolve_safe_storage_path(dest_dir, fname)

    try:
        tts_res = await external_provider_registry.synthesize_elevenlabs_tts(
            text=req.text,
            voice_id=req.voice_id,
            out_path=dest_path,
            model_id=req.model_id,
            workspace_id=req.workspace_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=redact_secrets(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"ElevenLabs synthesis failed: {redact_secrets(exc)}") from exc

    rel_storage = to_relative_storage_path(dest_path, settings.MEDIA_STORAGE_ROOT)
    media = MediaAsset(
        id=asset_id,
        workspace_id=req.workspace_id,
        project_id=proj_id,
        uploaded_by_id=user.user_id,
        file_name=fname,
        file_path=rel_storage,
        mime_type="audio/mpeg",
        file_size_bytes=tts_res["file_size_bytes"],
        status="ready",
        rights_confirmed=True,
    )
    db.add(media)
    await db.commit()
    return APIResponse(
        data={
            **tts_res,
            "id": asset_id,
            "stream_url": f"/api/v1/media/{asset_id}/stream",
        }
    )


@providers_router.post("/{provider_id}/diagnose", response_model=APIResponse[Dict[str, Any]], summary="Run Structured Diagnostics on One Provider")
async def diagnose_one_provider(
    provider_id: str,
    workspace_id: str = Query(...),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    try:
        res = await external_provider_registry.diagnose_provider(provider_id, workspace_id=workspace_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return APIResponse(data=res)


@providers_router.post("/ai/generate", response_model=APIResponse[Dict[str, Any]], summary="Generate Real AI Output via Live Provider Discovery")
async def generate_live_ai(
    req: LiveGenerateRequest,
    request: Request,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    rid, cancel_ev = active_request_registry.register(
        request_id=req.request_id,
        task=asyncio.current_task(),
        user_id=user.user_id,
        workspace_id=req.workspace_id,
    )

    async def _watch_disconnect():
        while not cancel_ev.is_set():
            if await request.is_disconnected():
                active_request_registry.cancel(rid)
                break
            await asyncio.sleep(0.25)

    watcher = asyncio.create_task(_watch_disconnect())
    try:
        res = await external_provider_registry.generate_live(
            prompt=req.prompt,
            system_prompt=req.system_prompt,
            provider_id=req.provider_id,
            model=req.model,
            temperature=req.temperature,
            max_tokens=req.max_tokens,
            json_mode=req.json_mode,
            required_capability=req.required_capability,
            request_id=rid,
            cancel_event=cancel_ev,
            workspace_id=req.workspace_id,
            user_id=user.user_id,
        )
    except asyncio.CancelledError as exc:
        raise HTTPException(status_code=499 if hasattr(status, "HTTP_499_CLIENT_CLOSED_REQUEST") else 400, detail="AI request cancelled.") from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=redact_secrets(exc)) from exc
    finally:
        cancel_ev.set()
        watcher.cancel()
        active_request_registry.unregister(rid)
    return APIResponse(data=res)


# ---------- External Asset Discovery Endpoints ----------

@external_assets_router.get("/search", response_model=APIResponse[Dict[str, Any]], summary="Search Openverse, Unsplash, Pixabay & Iconify")
async def search_external_assets(
    q: str = Query(default="studio", max_length=120),
    asset_type: str = Query(default="all"),
    source: str = Query(default="all"),
    commercial_only: bool = Query(default=True),
    page: int = Query(default=1, ge=1, le=20),
    page_size: int = Query(default=12, ge=1, le=24),
    workspace_id: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if workspace_id:
        await get_user_workspace_role(workspace_id, user, db)
    data = await external_asset_service.search(
        query=q,
        asset_type=asset_type,
        source=source,
        commercial_only=commercial_only,
        page=page,
        page_size=page_size,
        workspace_id=workspace_id,
    )
    return APIResponse(data=data)


@external_assets_router.post("/unsplash/download", response_model=APIResponse[Dict[str, Any]], summary="Track Unsplash Download Event per API Guidelines")
async def track_unsplash_download(
    req: UnsplashDownloadTrackRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(req.workspace_id, user, db)
    try:
        data = await external_asset_service.trigger_unsplash_download(req.download_location, workspace_id=req.workspace_id)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=redact_secrets(exc)) from exc
    return APIResponse(data=data)


@external_assets_router.post("/import", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Import External Licensed Asset into Workspace MediaAssets")
async def import_external_asset(
    req: ExternalImportRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    proj_id = await resolve_workspace_project_id(req.workspace_id, req.project_id, user.user_id, db)

    try:
        downloaded = await external_asset_service.import_asset_file(req.asset, workspace_id=req.workspace_id)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    dest_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, req.workspace_id)
    os.makedirs(dest_dir, exist_ok=True)
    asset_id = str(uuid.uuid4())
    dest_name = f"ext_{asset_id[:8]}_{downloaded['file_name']}"
    dest_path = resolve_safe_storage_path(dest_dir, dest_name)
    shutil.move(downloaded["local_path"], dest_path)
    rel_storage = to_relative_storage_path(dest_path, settings.MEDIA_STORAGE_ROOT)

    media = MediaAsset(
        id=asset_id,
        workspace_id=req.workspace_id,
        project_id=proj_id,
        uploaded_by_id=user.user_id,
        file_name=downloaded["file_name"],
        file_path=rel_storage,
        mime_type=downloaded["mime_type"],
        file_size_bytes=downloaded["file_size_bytes"],
        status="ready",
        rights_confirmed=True,
    )
    db.add(media)
    await db.commit()

    return APIResponse(
        data={
            "id": asset_id,
            "workspace_id": req.workspace_id,
            "project_id": proj_id,
            "file_name": downloaded["file_name"],
            "mime_type": downloaded["mime_type"],
            "file_size_bytes": downloaded["file_size_bytes"],
            "status": "ready",
            "stream_url": f"/api/v1/media/{asset_id}/stream",
            "source": downloaded.get("source"),
            "license": downloaded.get("license"),
            "attribution_text": downloaded.get("attribution_text"),
        }
    )
