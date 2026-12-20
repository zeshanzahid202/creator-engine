"""
Creator Engine — Workspace Asset Management, Global Search & License Manifest API (`/api/v1/library`)
Manages favorites, recents, custom collections, reusable brand assets, reusable text styles,
global search across templates/elements/stock/fonts/audio, and persistent license attribution records.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.schemas.common import APIResponse
from engines.media.creative_elements import list_creative_elements
from engines.media.library_state import (
    add_item_to_collection,
    build_unified_license_manifest,
    create_custom_collection,
    delete_custom_collection,
    load_library_state,
    record_license_entry,
    record_recent_item,
    remove_brand_asset,
    remove_item_from_collection,
    save_text_style,
    toggle_favorite_item,
    upsert_brand_asset,
)
from engines.media.stock_library import list_stock_items
from engines.media.typevault import list_fonts
from engines.reflow.reflow_solver import get_scene_templates

router = APIRouter()


class LibraryItemPayload(BaseModel):
    workspace_id: str
    item: Dict[str, Any]


class CollectionCreatePayload(BaseModel):
    workspace_id: str
    name: str = Field(..., min_length=2, max_length=80)
    description: str = ""


class CollectionItemPayload(BaseModel):
    workspace_id: str
    item: Dict[str, Any]


class BrandAssetPayload(BaseModel):
    workspace_id: str
    title: str
    assetRef: str
    kind: str = "logo"
    category: str = "brand_logo"
    previewUrl: Optional[str] = None
    brandVersionId: Optional[str] = None
    license: str = "Workspace Owned / CC0"
    attribution: Optional[str] = None


class TextStylePayload(BaseModel):
    workspace_id: str
    style: Dict[str, Any]


class LicenseRecordPayload(BaseModel):
    workspace_id: str
    entry: Dict[str, Any]


@router.get("/state", response_model=APIResponse[Dict[str, Any]], summary="Load Workspace Library State (Favorites, Recent, Collections, Brand Assets, Text Styles)")
async def get_library_state_endpoint(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=load_library_state(workspace_id))


@router.post("/favorites/toggle", response_model=APIResponse[Dict[str, Any]], summary="Toggle Favorite Asset / Template / Font")
async def toggle_favorite_endpoint(
    req: LibraryItemPayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(req.workspace_id, user, db)
    try:
        res = toggle_favorite_item(req.workspace_id, req.item)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return APIResponse(data=res)


@router.post("/recent", response_model=APIResponse[Dict[str, Any]], summary="Record Recently Used Creative Asset")
async def record_recent_endpoint(
    req: LibraryItemPayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(req.workspace_id, user, db)
    try:
        res = record_recent_item(req.workspace_id, req.item)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return APIResponse(data=res)


@router.post("/collections", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Create Custom Asset Collection")
async def create_collection_endpoint(
    req: CollectionCreatePayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    try:
        res = create_custom_collection(req.workspace_id, req.name, req.description)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return APIResponse(data=res)


@router.post("/collections/{collection_id}/items", response_model=APIResponse[Dict[str, Any]], summary="Add Asset to Custom Collection")
async def add_collection_item_endpoint(
    collection_id: str,
    req: CollectionItemPayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(req.workspace_id, user, db)
    try:
        res = add_item_to_collection(req.workspace_id, collection_id, req.item)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return APIResponse(data=res)


@router.delete("/collections/{collection_id}/items/{item_id}", response_model=APIResponse[Dict[str, Any]], summary="Remove Asset from Custom Collection")
async def remove_collection_item_endpoint(
    collection_id: str,
    item_id: str,
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    try:
        res = remove_item_from_collection(workspace_id, collection_id, item_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return APIResponse(data=res)


@router.delete("/collections/{collection_id}", response_model=APIResponse[Dict[str, Any]], summary="Delete Custom Collection")
async def delete_collection_endpoint(
    collection_id: str,
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=delete_custom_collection(workspace_id, collection_id))


@router.post("/brand-assets", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Pin Reusable Brand Asset to Workspace Kit")
async def pin_brand_asset_endpoint(
    req: BrandAssetPayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    res = upsert_brand_asset(req.workspace_id, req.model_dump())
    return APIResponse(data=res)


@router.delete("/brand-assets/{brand_asset_id}", response_model=APIResponse[Dict[str, Any]], summary="Remove Reusable Brand Asset")
async def unpin_brand_asset_endpoint(
    brand_asset_id: str,
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=remove_brand_asset(workspace_id, brand_asset_id))


@router.post("/text-styles", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Save Reusable Typography Style Preset")
async def save_text_style_endpoint(
    req: TextStylePayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(req.workspace_id, user, db)
    return APIResponse(data=save_text_style(req.workspace_id, req.style))


@router.post("/licenses/record", response_model=APIResponse[Dict[str, Any]], summary="Persist Asset License & Attribution Entry")
async def record_license_endpoint(
    req: LicenseRecordPayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(req.workspace_id, user, db)
    return APIResponse(data=record_license_entry(req.workspace_id, req.entry))


@router.get("/license-manifest", response_model=APIResponse[Dict[str, Any]], summary="Export Workspace Unified License & Attribution Manifest")
async def get_license_manifest_endpoint(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    return APIResponse(data=build_unified_license_manifest(workspace_id))


@router.get("/search", response_model=APIResponse[Dict[str, Any]], summary="Global Cross-Catalog Search (Templates, Elements, Stock, Audio, Fonts)")
async def global_search_endpoint(
    q: str = Query(default=""),
    category: str = Query(default="all"),
    user: AuthenticatedUser = Depends(get_current_user),
):
    _ = user
    from engines.media.audio_library import list_audio_resources

    qn = (q or "").strip().lower()
    cat = (category or "all").strip().lower()

    tpl_hits = []
    if cat in ("all", "templates"):
        for t in get_scene_templates():
            hay = f"{t['templateId']} {t['name']} {t.get('category','')} {t.get('industry','')} {t.get('description','')}".lower()
            if not qn or qn in hay:
                tpl_hits.append(
                    {
                        "id": t["templateId"],
                        "itemType": "template",
                        "title": t["name"],
                        "category": t.get("category", "General"),
                        "industry": t.get("industry", "Creative"),
                        "aspectRatio": t.get("aspectRatio", "1:1"),
                        "license": "CC0-1.0",
                    }
                )

    el_hits = []
    if cat in ("all", "elements"):
        el_hits = list_creative_elements(query=qn)["items"]

    stk_hits = []
    if cat in ("all", "stock"):
        stk_hits = list_stock_items(kind="all", query=qn)

    aud_hits = []
    if cat in ("all", "audio"):
        aud_hits = list_audio_resources(query=qn)["items"]

    font_hits = []
    if cat in ("all", "fonts"):
        font_hits = list_fonts(q=qn)["fonts"][:25]

    return APIResponse(
        data={
            "query": q,
            "templates": tpl_hits,
            "elements": el_hits,
            "stock": stk_hits,
            "audio": aud_hits,
            "fonts": font_hits,
        }
    )
