import io
import json
import uuid
import zipfile
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.dependencies import get_current_user, AuthenticatedUser, get_user_workspace_role
from app.models.creative import CopyDocument, SceneDocument, SceneRevision
from app.models.projects import Project, ProjectSetting
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectSettingResponse
)
from app.schemas.common import APIResponse, PaginationMeta

router = APIRouter()


class ProjectSettingsUpdateRequest(BaseModel):
    target_aspect_ratio: Optional[str] = None
    target_platform: Optional[str] = None
    preferred_clip_length: Optional[str] = None
    caption_style: Optional[str] = None
    color_preset: Optional[str] = None
    audio_normalized: Optional[bool] = None
    ai_speaker_tracking: Optional[bool] = None


class ProjectImportRequest(BaseModel):
    workspace_id: str
    bundle: Dict[str, Any]
    title_override: Optional[str] = None


def _serialize_project(project: Project, settings_obj: Optional[ProjectSetting] = None) -> ProjectResponse:
    st_obj = settings_obj if settings_obj is not None else getattr(project, "settings", None)
    st_resp = None
    if st_obj:
        st_resp = ProjectSettingResponse(
            target_aspect_ratio=st_obj.target_aspect_ratio,
            target_platform=st_obj.target_platform,
            preferred_clip_length=st_obj.preferred_clip_length,
            caption_style=st_obj.caption_style,
            color_preset=st_obj.color_preset,
            audio_normalized=st_obj.audio_normalized,
            ai_speaker_tracking=st_obj.ai_speaker_tracking,
        )
    return ProjectResponse(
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
        settings=st_resp,
    )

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
        thumbnail_url=None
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


@router.post("/{project_id}/duplicate", response_model=APIResponse[ProjectResponse], status_code=status.HTTP_201_CREATED, summary="Duplicate Project and Creative Documents")
async def duplicate_project(
    project_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    src = (
        await db.execute(select(Project).options(selectinload(Project.settings)).where(Project.id == project_id))
    ).scalar_one_or_none()
    if not src:
        raise HTTPException(status_code=404, detail="Project not found.")
    role = await get_user_workspace_role(src.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot duplicate projects.")

    new_proj_id = str(uuid.uuid4())
    dup = Project(
        id=new_proj_id,
        workspace_id=src.workspace_id,
        created_by_id=user.user_id,
        title=f"{src.title} (Copy)"[:255],
        description=src.description,
        project_type=src.project_type,
        status="draft",
        thumbnail_url=src.thumbnail_url,
        duration_seconds=src.duration_seconds,
        clips_count=src.clips_count,
    )
    db.add(dup)

    src_set = src.settings
    dup_set = ProjectSetting(
        id=str(uuid.uuid4()),
        project_id=new_proj_id,
        target_aspect_ratio=src_set.target_aspect_ratio if src_set else "9:16",
        target_platform=src_set.target_platform if src_set else "tiktok",
        preferred_clip_length=src_set.preferred_clip_length if src_set else "30-60s",
        caption_style=src_set.caption_style if src_set else "viral_karaoke",
        color_preset=src_set.color_preset if src_set else "default",
        audio_normalized=src_set.audio_normalized if src_set else True,
        ai_speaker_tracking=src_set.ai_speaker_tracking if src_set else True,
    )
    db.add(dup_set)
    await db.flush()

    # Clone linked SceneDocuments & CopyDocuments cleanly
    scenes = (await db.execute(select(SceneDocument).where(SceneDocument.project_id == src.id))).scalars().all()
    for scn in scenes:
        new_sid = f"scn_{uuid.uuid4().hex[:10]}"
        sg = json.loads(scn.scene_json)
        sg["id"] = new_sid
        cloned_json = json.dumps(sg)
        db.add(
            SceneDocument(
                id=new_sid,
                workspace_id=src.workspace_id,
                project_id=new_proj_id,
                brand_version_id=scn.brand_version_id,
                title=f"{scn.title} (Copy)"[:255],
                kind=scn.kind,
                current_version_no=1,
                scene_json=cloned_json,
                quality_score=scn.quality_score,
                created_by_id=user.user_id,
            )
        )
        await db.flush()
        db.add(
            SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=new_sid,
                workspace_id=src.workspace_id,
                version_no=1,
                scene_json=cloned_json,
                content_hash=f"dup-{uuid.uuid4().hex[:8]}",
                change_summary=f"Duplicated from project {src.id[:8]}",
                created_by_id=user.user_id,
            )
        )

    copies = (await db.execute(select(CopyDocument).where(CopyDocument.project_id == src.id))).scalars().all()
    for cp in copies:
        db.add(
            CopyDocument(
                id=str(uuid.uuid4()),
                workspace_id=src.workspace_id,
                project_id=new_proj_id,
                brand_version_id=cp.brand_version_id,
                doc_type=cp.doc_type,
                title=cp.title,
                body=cp.body,
                hooks_json=cp.hooks_json,
                hashtags_json=cp.hashtags_json,
                compliance_json=cp.compliance_json,
                generation_mode=cp.generation_mode,
                created_by_id=user.user_id,
            )
        )

    await db.commit()
    await db.refresh(dup)
    return APIResponse(data=_serialize_project(dup, dup_set), message="Project duplicated successfully.")


@router.post("/{project_id}/archive", response_model=APIResponse[ProjectResponse], summary="Archive Project")
async def archive_project(
    project_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = (
        await db.execute(select(Project).options(selectinload(Project.settings)).where(Project.id == project_id))
    ).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    role = await get_user_workspace_role(project.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    project.status = "archived"
    await db.commit()
    await db.refresh(project)
    return APIResponse(data=_serialize_project(project), message="Project archived.")


@router.post("/{project_id}/restore", response_model=APIResponse[ProjectResponse], summary="Restore Archived Project")
async def restore_project(
    project_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = (
        await db.execute(select(Project).options(selectinload(Project.settings)).where(Project.id == project_id))
    ).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    role = await get_user_workspace_role(project.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    project.status = "draft"
    await db.commit()
    await db.refresh(project)
    return APIResponse(data=_serialize_project(project), message="Project restored to active drafts.")


@router.put("/{project_id}/settings", response_model=APIResponse[ProjectSettingResponse], summary="Update Project Settings")
async def update_project_settings(
    project_id: str,
    req: ProjectSettingsUpdateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = (
        await db.execute(select(Project).options(selectinload(Project.settings)).where(Project.id == project_id))
    ).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    role = await get_user_workspace_role(project.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    st = project.settings
    if not st:
        st = ProjectSetting(id=str(uuid.uuid4()), project_id=project.id)
        db.add(st)

    for field_name in (
        "target_aspect_ratio",
        "target_platform",
        "preferred_clip_length",
        "caption_style",
        "color_preset",
        "audio_normalized",
        "ai_speaker_tracking",
    ):
        val = getattr(req, field_name)
        if val is not None:
            setattr(st, field_name, val)

    await db.commit()
    await db.refresh(st)
    return APIResponse(
        data=ProjectSettingResponse(
            target_aspect_ratio=st.target_aspect_ratio,
            target_platform=st.target_platform,
            preferred_clip_length=st.preferred_clip_length,
            caption_style=st.caption_style,
            color_preset=st.color_preset,
            audio_normalized=st.audio_normalized,
            ai_speaker_tracking=st.ai_speaker_tracking,
        ),
        message="Project settings updated.",
    )


@router.get("/{project_id}/export", summary="Export Portable .ceproj JSON or ZIP Project Bundle")
async def export_project_bundle(
    project_id: str,
    bundle_format: str = Query("ceproj", alias="format"),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    project = (
        await db.execute(select(Project).options(selectinload(Project.settings)).where(Project.id == project_id))
    ).scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    await get_user_workspace_role(project.workspace_id, user, db)

    scenes = (await db.execute(select(SceneDocument).where(SceneDocument.project_id == project.id))).scalars().all()
    copies = (await db.execute(select(CopyDocument).where(CopyDocument.project_id == project.id))).scalars().all()

    bundle = {
        "schemaVersion": "1.0",
        "format": "creator-engine-project",
        "exportedAt": datetime.now(timezone.utc).isoformat(),
        "project": {
            "id": project.id,
            "title": project.title,
            "description": project.description,
            "project_type": project.project_type,
            "status": project.status,
        },
        "settings": {
            "target_aspect_ratio": project.settings.target_aspect_ratio if project.settings else "9:16",
            "target_platform": project.settings.target_platform if project.settings else "tiktok",
            "preferred_clip_length": project.settings.preferred_clip_length if project.settings else "30-60s",
            "caption_style": project.settings.caption_style if project.settings else "viral_karaoke",
            "color_preset": project.settings.color_preset if project.settings else "default",
            "audio_normalized": project.settings.audio_normalized if project.settings else True,
            "ai_speaker_tracking": project.settings.ai_speaker_tracking if project.settings else True,
        },
        "scenes": [
            {
                "id": s.id,
                "title": s.title,
                "kind": s.kind,
                "brand_version_id": s.brand_version_id,
                "quality_score": s.quality_score,
                "scene_graph": json.loads(s.scene_json),
            }
            for s in scenes
        ],
        "copy_documents": [
            {
                "id": c.id,
                "doc_type": c.doc_type,
                "title": c.title,
                "body": c.body,
                "hooks": json.loads(c.hooks_json or "[]"),
                "hashtags": json.loads(c.hashtags_json or "[]"),
                "generation_mode": c.generation_mode,
            }
            for c in copies
        ],
    }

    safe_slug = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in project.title)[:48] or "project"
    if bundle_format.lower() == "zip":
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(f"{safe_slug}.ceproj", json.dumps(bundle, indent=2))
            for idx, s in enumerate(bundle["scenes"], start=1):
                zf.writestr(f"scenes/{idx:02d}_{s['id']}.json", json.dumps(s["scene_graph"], indent=2))
            for idx, c in enumerate(bundle["copy_documents"], start=1):
                zf.writestr(f"copy/{idx:02d}_{c['doc_type']}.md", f"# {c['title']}\n\n{c['body']}\n")
        return Response(
            content=buf.getvalue(),
            media_type="application/zip",
            headers={"Content-Disposition": f'attachment; filename="{safe_slug}.ceproj.zip"'},
        )

    return Response(
        content=json.dumps(bundle, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="{safe_slug}.ceproj"'},
    )


@router.post("/import", response_model=APIResponse[ProjectResponse], status_code=status.HTTP_201_CREATED, summary="Import Portable .ceproj Bundle into Workspace")
async def import_project_bundle(
    req: ProjectImportRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Viewers cannot import projects.")

    b_proj = req.bundle.get("project") if isinstance(req.bundle, dict) else None
    if not isinstance(b_proj, dict) or not str(b_proj.get("title") or "").strip():
        raise HTTPException(status_code=422, detail="Invalid .ceproj bundle: missing project.title.")

    new_proj_id = str(uuid.uuid4())
    title = (req.title_override or str(b_proj["title"])).strip()[:255]
    proj = Project(
        id=new_proj_id,
        workspace_id=req.workspace_id,
        created_by_id=user.user_id,
        title=title,
        description=b_proj.get("description"),
        project_type=str(b_proj.get("project_type") or "editor"),
        status="draft",
    )
    db.add(proj)

    b_set = req.bundle.get("settings") or {}
    st_obj = ProjectSetting(
        id=str(uuid.uuid4()),
        project_id=new_proj_id,
        target_aspect_ratio=str(b_set.get("target_aspect_ratio") or "9:16"),
        target_platform=str(b_set.get("target_platform") or "tiktok"),
        preferred_clip_length=str(b_set.get("preferred_clip_length") or "30-60s"),
        caption_style=str(b_set.get("caption_style") or "viral_karaoke"),
        color_preset=str(b_set.get("color_preset") or "default"),
        audio_normalized=bool(b_set.get("audio_normalized", True)),
        ai_speaker_tracking=bool(b_set.get("ai_speaker_tracking", True)),
    )
    db.add(st_obj)
    await db.flush()

    for s_item in req.bundle.get("scenes") or []:
        if not isinstance(s_item, dict) or not isinstance(s_item.get("scene_graph"), dict):
            continue
        new_sid = f"scn_{uuid.uuid4().hex[:10]}"
        sg = dict(s_item["scene_graph"])
        sg["id"] = new_sid
        sg_json = json.dumps(sg)
        db.add(
            SceneDocument(
                id=new_sid,
                workspace_id=req.workspace_id,
                project_id=new_proj_id,
                title=str(s_item.get("title") or title)[:255],
                kind=str(s_item.get("kind") or "graphic"),
                current_version_no=1,
                scene_json=sg_json,
                quality_score=int(s_item.get("quality_score") or 0),
                created_by_id=user.user_id,
            )
        )
        await db.flush()
        db.add(
            SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=new_sid,
                workspace_id=req.workspace_id,
                version_no=1,
                scene_json=sg_json,
                content_hash=f"imp-{uuid.uuid4().hex[:8]}",
                change_summary="Imported from .ceproj bundle",
                created_by_id=user.user_id,
            )
        )

    for c_item in req.bundle.get("copy_documents") or []:
        if not isinstance(c_item, dict) or not c_item.get("body"):
            continue
        db.add(
            CopyDocument(
                id=str(uuid.uuid4()),
                workspace_id=req.workspace_id,
                project_id=new_proj_id,
                doc_type=str(c_item.get("doc_type") or "social_caption"),
                title=str(c_item.get("title") or "Imported Copy")[:255],
                body=str(c_item["body"]),
                hooks_json=json.dumps(c_item.get("hooks") or []),
                hashtags_json=json.dumps(c_item.get("hashtags") or []),
                compliance_json="{}",
                generation_mode=str(c_item.get("generation_mode") or "deterministic"),
                created_by_id=user.user_id,
            )
        )

    await db.commit()
    await db.refresh(proj)
    return APIResponse(data=_serialize_project(proj, st_obj), message="Project bundle imported cleanly.")
