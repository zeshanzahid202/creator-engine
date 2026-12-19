"""
Creator Engine — External Provider Registry & Unified Asset Discovery API
Routes:
- `/api/v1/providers/*` (live discovery, encrypted vault credentials, policy toggles, real AI generation)
- `/api/v1/assets/external/*` (Openverse, Unsplash w/ download tracking, Pixabay w/ 24h cache, Iconify, Pexels locked)
"""

from __future__ import annotations

import os
import shutil
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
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
from app.core.storage_security import resolve_safe_storage_path
from app.models.projects import MediaAsset
from app.schemas.common import APIResponse
from engines.intelligence.external_providers import PROVIDER_DEFINITIONS, external_provider_registry
from engines.media.external_assets import external_asset_service

providers_router = APIRouter()
external_assets_router = APIRouter()


class CredentialSaveRequest(BaseModel):
    workspace_id: str
    api_key: str = Field(..., min_length=1, max_length=512)


class ProviderSettingsRequest(BaseModel):
    workspace_id: str
    offline_mode: Optional[bool] = None
    free_only_mode: Optional[bool] = None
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


class ExternalImportRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    asset: Dict[str, Any]


class UnsplashDownloadTrackRequest(BaseModel):
    workspace_id: str
    download_location: str


@providers_router.get("/", response_model=APIResponse[Dict[str, Any]], summary="List Registered External & Local Providers")
async def list_external_providers(user: AuthenticatedUser = Depends(get_current_user)):
    _ = user
    return APIResponse(data=await external_provider_registry.list_providers(probe_ollama=True))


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
    return APIResponse(data={"settings": external_provider_registry.vault.update_settings(updates)})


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
    external_provider_registry.vault.set_secret(provider_id, req.api_key)
    refreshed = await external_provider_registry.test_provider(provider_id)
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
    external_provider_registry.vault.delete_secret(provider_id)
    external_provider_registry._last_probe.pop(provider_id, None)
    data = await external_provider_registry.list_providers(probe_ollama=False)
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
        res = await external_provider_registry.test_provider(provider_id)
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
        res = await external_provider_registry.discover_models(provider_id, free_only=free_only)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return APIResponse(data=res)


@providers_router.post("/ai/generate", response_model=APIResponse[Dict[str, Any]], summary="Generate Real AI Output via Live Provider Discovery")
async def generate_live_ai(
    req: LiveGenerateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    try:
        res = await external_provider_registry.generate_live(
            prompt=req.prompt,
            system_prompt=req.system_prompt,
            provider_id=req.provider_id,
            model=req.model,
            temperature=req.temperature,
            max_tokens=req.max_tokens,
            json_mode=req.json_mode,
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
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
):
    data = await external_asset_service.search(
        query=q,
        asset_type=asset_type,
        source=source,
        commercial_only=commercial_only,
        page=page,
        page_size=page_size,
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
        data = await external_asset_service.trigger_unsplash_download(req.download_location)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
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
    rel_storage = os.path.relpath(dest_path, settings.MEDIA_STORAGE_ROOT).replace("\\", "/")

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
