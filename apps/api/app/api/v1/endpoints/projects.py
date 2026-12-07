import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.dependencies import get_current_user, AuthenticatedUser, get_user_workspace_role
from app.models.projects import Project, ProjectSetting
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectSettingResponse
)
from app.schemas.common import APIResponse, PaginationMeta

router = APIRouter()

@router.get("/", response_model=APIResponse[List[ProjectResponse]], summary="List Projects in Workspace")
async def list_projects(
    workspace_id: str,
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await get_user_workspace_role(workspace_id, user, db)

    conditions = [Project.workspace_id == workspace_id]
    if status_filter and status_filter != "all":
        conditions.append(Project.status == status_filter)
    if search:
        conditions.append(Project.title.ilike(f"%{search}%"))

    # Count total
    count_stmt = select(func.count(Project.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0

    # Fetch rows
    stmt = (
        select(Project)
        .options(selectinload(Project.settings))
        .where(and_(*conditions))
        .order_by(desc(Project.created_at))
        .offset((page - 1) * limit)
        .limit(limit)
    )
    res = await db.execute(stmt)
    projects = res.scalars().all()

    items = []
    for p in projects:
        st_resp = None
        if p.settings:
            st_resp = ProjectSettingResponse(
                target_aspect_ratio=p.settings.target_aspect_ratio,
                target_platform=p.settings.target_platform,
                preferred_clip_length=p.settings.preferred_clip_length,
                caption_style=p.settings.caption_style,
                color_preset=p.settings.color_preset,
                audio_normalized=p.settings.audio_normalized,
                ai_speaker_tracking=p.settings.ai_speaker_tracking
            )
        items.append(ProjectResponse(
            id=p.id,
            workspace_id=p.workspace_id,
            created_by_id=p.created_by_id,
            title=p.title,
            description=p.description,
            project_type=p.project_type,
            status=p.status,
            thumbnail_url=p.thumbnail_url,
            duration_seconds=p.duration_seconds,
            clips_count=p.clips_count,
            created_at=p.created_at,
            updated_at=p.updated_at,
            settings=st_resp
        ))

    meta = PaginationMeta(
        page=page,
        limit=limit,
        total=total,
        pages=(total + limit - 1) // limit if limit else 1
    )

    return APIResponse(data=items, meta=meta)

@router.post("/", response_model=APIResponse[ProjectResponse], status_code=status.HTTP_201_CREATED, summary="Create Project")
async def create_project(
    req: ProjectCreate,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot create projects.")

    project_id = str(uuid.uuid4())
    project = Project(
        id=project_id,
        workspace_id=req.workspace_id,
        created_by_id=user.user_id,
        title=req.title,
        description=req.description,
        project_type=req.project_type,
        status="draft",
        thumbnail_url="https://images.unsplash.com/photo-1590602847861-f357a9332bbc?w=600&auto=format&fit=crop&q=80"
    )
    db.add(project)

    settings_obj = ProjectSetting(
        id=str(uuid.uuid4()),
        project_id=project_id,
        target_aspect_ratio=req.target_aspect_ratio or "9:16",
        target_platform=req.target_platform or "tiktok",
        preferred_clip_length=req.preferred_clip_length or "30-60s",
        caption_style=req.caption_style or "viral_karaoke"
    )
    db.add(settings_obj)

    await db.commit()

    return APIResponse(
        data=ProjectResponse(
            id=project.id,
            workspace_id=project.workspace_id,
            created_by_id=project.created_by_id,
            title=project.title,
            description=project.description,
            project_type=project.project_type,
            status=project.status,
            thumbnail_url=project.thumbnail_url,
            duration_seconds=project.duration_seconds,
            clips_count=project.clips_count,
            created_at=project.created_at,
            updated_at=project.updated_at,
            settings=ProjectSettingResponse(
                target_aspect_ratio=settings_obj.target_aspect_ratio,
                target_platform=settings_obj.target_platform,
                preferred_clip_length=settings_obj.preferred_clip_length,
                caption_style=settings_obj.caption_style,
                color_preset=settings_obj.color_preset,
                audio_normalized=settings_obj.audio_normalized,
                ai_speaker_tracking=settings_obj.ai_speaker_tracking
            )
        ),
        message="Project created successfully."
    )

@router.get("/{project_id}", response_model=APIResponse[ProjectResponse], summary="Get Project by ID")
async def get_project(
    project_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = (
        select(Project)
        .options(selectinload(Project.settings))
        .where(Project.id == project_id)
    )
    res = await db.execute(stmt)
    project = res.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    await get_user_workspace_role(project.workspace_id, user, db)

    st_resp = None
    if project.settings:
        st_resp = ProjectSettingResponse(
            target_aspect_ratio=project.settings.target_aspect_ratio,
            target_platform=project.settings.target_platform,
            preferred_clip_length=project.settings.preferred_clip_length,
            caption_style=project.settings.caption_style,
            color_preset=project.settings.color_preset,
            audio_normalized=project.settings.audio_normalized,
            ai_speaker_tracking=project.settings.ai_speaker_tracking
        )

    return APIResponse(
        data=ProjectResponse(
            id=project.id,
            workspace_id=project.workspace_id,
            created_by_id=project.created_by_id,
            title=project.title,
            description=project.description,
            project_type=project.project_type,
            status=project.status,
            thumbnail_url=project.thumbnail_url,
            duration_seconds=project.duration_seconds,
            clips_count=project.clips_count,
            created_at=project.created_at,
            updated_at=project.updated_at,
            settings=st_resp
        )
    )

@router.patch("/{project_id}", response_model=APIResponse[ProjectResponse], summary="Update Project")
async def update_project(
    project_id: str,
    req: ProjectUpdate,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Project).where(Project.id == project_id)
    project = (await db.execute(stmt)).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    role = await get_user_workspace_role(project.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot edit projects.")

    if req.title is not None:
        project.title = req.title
    if req.description is not None:
        project.description = req.description
    if req.status is not None:
        project.status = req.status
    if req.thumbnail_url is not None:
        project.thumbnail_url = req.thumbnail_url

    await db.commit()

    return APIResponse(
        data=ProjectResponse(
            id=project.id,
            workspace_id=project.workspace_id,
            created_by_id=project.created_by_id,
            title=project.title,
            description=project.description,
            project_type=project.project_type,
            status=project.status,
            thumbnail_url=project.thumbnail_url,
            duration_seconds=project.duration_seconds,
            clips_count=project.clips_count,
            created_at=project.created_at,
            updated_at=project.updated_at
        ),
        message="Project updated successfully."
    )

@router.delete("/{project_id}", response_model=APIResponse[dict], summary="Delete Project")
async def delete_project(
    project_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Project).where(Project.id == project_id)
    project = (await db.execute(stmt)).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")

    role = await get_user_workspace_role(project.workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only owners and admins can delete projects.")

    await db.delete(project)
    await db.commit()

    return APIResponse(data={"deleted_id": project_id}, message="Project deleted successfully.")
