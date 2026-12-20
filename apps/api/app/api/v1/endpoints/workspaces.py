import json
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.config.settings import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user, AuthenticatedUser, get_user_workspace_role, require_workspace_permission
from app.core.storage_security import resolve_safe_storage_path
from app.models.identity import Workspace, WorkspaceMember, Profile, UserPreference
from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspaceResponse,
    MemberAddRequest,
    MemberResponse
)
from app.schemas.common import APIResponse

router = APIRouter()

@router.get("/", response_model=APIResponse[List[WorkspaceResponse]], summary="List Workspaces for Authenticated User")
async def list_workspaces(
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(Workspace, WorkspaceMember.role)
        .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
        .where(WorkspaceMember.user_id == user.user_id)
        .order_by(Workspace.is_personal.desc(), Workspace.created_at.asc())
    )
    res = await db.execute(stmt)
    results = []
    for ws, role in res.all():
        results.append(WorkspaceResponse(
            id=ws.id,
            name=ws.name,
            slug=ws.slug,
            owner_id=ws.owner_id,
            plan_tier=ws.plan_tier,
            logo_url=ws.logo_url,
            is_personal=ws.is_personal,
            created_at=ws.created_at,
            role=role
        ))

    return APIResponse(data=results)

@router.post("/", response_model=APIResponse[WorkspaceResponse], status_code=status.HTTP_201_CREATED, summary="Create New Workspace")
async def create_workspace(
    req: WorkspaceCreate,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    ws_id = str(uuid.uuid4())
    slug = f"{req.name.lower().replace(' ', '-')}-{ws_id[:6]}"

    workspace = Workspace(
        id=ws_id,
        name=req.name,
        slug=slug,
        owner_id=user.user_id,
        plan_tier="free",
        is_personal=False
    )
    db.add(workspace)

    member = WorkspaceMember(
        id=str(uuid.uuid4()),
        workspace_id=ws_id,
        user_id=user.user_id,
        role="owner"
    )
    db.add(member)

    await db.commit()

    return APIResponse(
        data=WorkspaceResponse(
            id=workspace.id,
            name=workspace.name,
            slug=workspace.slug,
            owner_id=workspace.owner_id,
            plan_tier=workspace.plan_tier,
            logo_url=workspace.logo_url,
            is_personal=workspace.is_personal,
            created_at=workspace.created_at,
            role="owner"
        ),
        message="Workspace created successfully."
    )

@router.get("/{workspace_id}", response_model=APIResponse[WorkspaceResponse], summary="Get Workspace by ID")
async def get_workspace(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    role = await get_user_workspace_role(workspace_id, user, db)

    stmt = select(Workspace).where(Workspace.id == workspace_id)
    res = await db.execute(stmt)
    ws = res.scalar_one_or_none()

    if not ws:
        raise HTTPException(status_code=404, detail="Workspace not found.")

    return APIResponse(
        data=WorkspaceResponse(
            id=ws.id,
            name=ws.name,
            slug=ws.slug,
            owner_id=ws.owner_id,
            plan_tier=ws.plan_tier,
            logo_url=ws.logo_url,
            is_personal=ws.is_personal,
            created_at=ws.created_at,
            role=role
        )
    )

@router.get("/{workspace_id}/members", response_model=APIResponse[List[MemberResponse]], summary="List Workspace Members")
async def list_workspace_members(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await get_user_workspace_role(workspace_id, user, db)

    stmt = (
        select(WorkspaceMember, Profile.email, Profile.full_name)
        .join(Profile, Profile.id == WorkspaceMember.user_id)
        .where(WorkspaceMember.workspace_id == workspace_id)
    )
    res = await db.execute(stmt)
    members = []
    for m, email, full_name in res.all():
        members.append(MemberResponse(
            id=m.id,
            workspace_id=m.workspace_id,
            user_id=m.user_id,
            email=email,
            full_name=full_name,
            role=m.role,
            created_at=m.created_at
        ))

    return APIResponse(data=members)

@router.post("/{workspace_id}/members", response_model=APIResponse[MemberResponse], summary="Add/Invite Member to Workspace")
async def add_workspace_member(
    workspace_id: str,
    req: MemberAddRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only owners and admins can invite members.")

    # Find existing registered profile by normalized email (do not auto-create placeholder profiles)
    normalized_email = req.email.strip().lower()
    stmt = select(Profile).where(Profile.email == normalized_email)
    res = await db.execute(stmt)
    target_profile = res.scalar_one_or_none()

    if not target_profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Target user account not found. User must register before joining workspace.",
        )

    if req.role not in ("admin", "editor", "reviewer", "viewer"):
        raise HTTPException(status_code=400, detail="Invalid workspace member role.")

    # Check if already member
    check_stmt = select(WorkspaceMember).where(
        WorkspaceMember.workspace_id == workspace_id,
        WorkspaceMember.user_id == target_profile.id
    )
    existing = (await db.execute(check_stmt)).scalar_one_or_none()
    if existing:
        if existing.role == "owner" and role != "owner":
            raise HTTPException(status_code=403, detail="Only a workspace owner can modify owner roles.")
        existing.role = req.role
        await db.commit()
        return APIResponse(
            data=MemberResponse(
                id=existing.id,
                workspace_id=workspace_id,
                user_id=target_profile.id,
                email=target_profile.email,
                full_name=target_profile.full_name,
                role=existing.role,
                created_at=existing.created_at
            ),
            message="Member role updated."
        )

    new_member = WorkspaceMember(
        id=str(uuid.uuid4()),
        workspace_id=workspace_id,
        user_id=target_profile.id,
        role=req.role
    )
    db.add(new_member)
    await db.commit()

    return APIResponse(
        data=MemberResponse(
            id=new_member.id,
            workspace_id=workspace_id,
            user_id=target_profile.id,
            email=target_profile.email,
            full_name=target_profile.full_name,
            role=new_member.role,
            created_at=new_member.created_at
        ),
        message="Member added successfully."
    )


class WorkspaceSettingsPayload(BaseModel):
    theme: str = "dark"
    reduced_motion: bool = False
    autosave_enabled: bool = True
    autosave_interval_sec: int = Field(default=15, ge=5, le=300)
    default_aspect: str = "1:1"
    default_caption_style: str = "viral_karaoke"
    active_brand_version_id: Optional[str] = None
    last_project_id: Optional[str] = None
    editor_preferences: Dict[str, Any] = Field(default_factory=dict)


def _workspace_settings_file(workspace_id: str) -> str:
    safe_dir = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, "workspace_settings")
    os.makedirs(safe_dir, exist_ok=True)
    return resolve_safe_storage_path(safe_dir, f"{workspace_id}.json")


@router.get("/{workspace_id}/settings", response_model=APIResponse[Dict[str, Any]], summary="Get Persistent Workspace Studio Settings")
async def get_workspace_settings(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    defaults = WorkspaceSettingsPayload().model_dump()
    settings_path = _workspace_settings_file(workspace_id)
    if os.path.isfile(settings_path):
        try:
            with open(settings_path, "r", encoding="utf-8") as fh:
                loaded = json.load(fh)
            if isinstance(loaded, dict):
                defaults.update(loaded)
        except Exception:
            pass
    else:
        pref = (
            await db.execute(select(UserPreference).where(UserPreference.user_id == user.user_id))
        ).scalar_one_or_none()
        if pref and pref.theme:
            defaults["theme"] = pref.theme
    return APIResponse(data=defaults)


@router.put("/{workspace_id}/settings", response_model=APIResponse[Dict[str, Any]], summary="Save Persistent Workspace Studio Settings")
async def update_workspace_settings(
    workspace_id: str,
    req: WorkspaceSettingsPayload,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to update workspace settings.")

    payload = req.model_dump()
    settings_path = _workspace_settings_file(workspace_id)
    with open(settings_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)

    pref = (
        await db.execute(select(UserPreference).where(UserPreference.user_id == user.user_id))
    ).scalar_one_or_none()
    if pref:
        pref.theme = req.theme
    else:
        db.add(UserPreference(id=str(uuid.uuid4()), user_id=user.user_id, theme=req.theme))
    await db.commit()
    return APIResponse(data=payload, message="Workspace studio settings saved persistently.")
