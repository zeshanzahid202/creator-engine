"""
Creator Engine — Creative Genome & Cross-Studio Intelligence Endpoints (`/api/v1/intelligence`)
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import (
    AuthenticatedUser,
    get_current_user,
    get_user_workspace_role,
    resolve_workspace_project_id,
)
from app.models.business import BrandKit
from app.models.creative import (
    BrandDNAVersion,
    Campaign,
    CampaignDeliverable,
    CopyDocument,
    CreativeGenomeProfile,
    ReviewRequest,
    SceneDocument,
)
from app.schemas.common import APIResponse
from engines.intelligence.creative_genome import enrich_genome_with_ai, synthesize_creative_genome
from engines.intelligence.cross_studio import (
    build_cross_studio_context,
    transfer_artifact_between_workspaces,
)

router = APIRouter()


class GenomeSynthesizeRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    brand_kit_id: Optional[str] = None
    approved_only: bool = True
    include_ai: bool = False
    provider_id: Optional[str] = None
    objective: str = "Plan high-consistency multi-channel campaign"


class CrossWorkspaceTransferRequest(BaseModel):
    source_workspace_id: str
    target_workspace_id: str
    resource_type: str  # "scene" | "copy" | "media_asset"
    resource_id: str
    target_project_id: Optional[str] = None


async def _load_and_build_genome(
    *,
    workspace_id: str,
    project_id: Optional[str],
    approved_only: bool,
    db: AsyncSession,
) -> Dict[str, Any]:
    kits = (await db.execute(select(BrandKit).where(BrandKit.workspace_id == workspace_id))).scalars().all()
    bvs = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.workspace_id == workspace_id))).scalars().all()
    scns = (await db.execute(select(SceneDocument).where(SceneDocument.workspace_id == workspace_id))).scalars().all()
    copy_docs = (await db.execute(select(CopyDocument).where(CopyDocument.workspace_id == workspace_id))).scalars().all()
    camps = (await db.execute(select(Campaign).where(Campaign.workspace_id == workspace_id))).scalars().all()
    delivs = (await db.execute(select(CampaignDeliverable).where(CampaignDeliverable.workspace_id == workspace_id))).scalars().all()
    revs = (await db.execute(select(ReviewRequest).where(ReviewRequest.workspace_id == workspace_id))).scalars().all()

    approved_scene_ids = {r.scene_id for r in revs if r.decision == "approved" and r.scene_id}
    return synthesize_creative_genome(
        workspace_id=workspace_id,
        brand_kits=[{"id": k.id, "name": k.name, "description": getattr(k, "description", "")} for k in kits],
        brand_versions=[{"id": b.id, "dna_json": b.dna_json} for b in bvs],
        scenes=[
            {
                "id": s.id,
                "project_id": s.project_id,
                "brand_version_id": s.brand_version_id,
                "scene_json": s.scene_json,
                "status": "approved" if s.id in approved_scene_ids else "draft",
            }
            for s in scns
        ],
        copy_docs=[
            {
                "id": c.id,
                "project_id": c.project_id,
                "tone": c.tone,
                "cta": c.cta,
                "doc_type": c.doc_type,
                "headline": c.headline,
                "hooks_json": c.hooks_json,
                "status": c.status,
            }
            for c in copy_docs
        ],
        campaigns=[
            {
                "id": c.id,
                "project_id": c.project_id,
                "brand_version_id": c.brand_version_id,
                "status": c.status,
            }
            for c in camps
        ],
        deliverables=[
            {
                "id": d.id,
                "campaign_id": d.campaign_id,
                "scene_id": d.scene_id,
                "copy_document_id": d.copy_document_id,
                "channel": d.channel,
                "aspect_ratio": d.aspect_ratio,
                "headline": d.headline,
                "cta": d.cta,
                "quality_score": d.quality_score,
                "approval_status": d.approval_status,
            }
            for d in delivs
        ],
        reviews=[
            {
                "id": r.id,
                "title": r.title,
                "decision": r.decision,
                "decided_by_name": r.decided_by_name,
                "decided_at": r.decided_at.isoformat() if r.decided_at else None,
                "scene_id": r.scene_id,
                "campaign_id": r.campaign_id,
            }
            for r in revs
        ],
        approved_only=approved_only,
        source_project_id=project_id,
    )


@router.get("/genome", response_model=APIResponse[Dict[str, Any]], summary="Compute & Retrieve Authorized Workspace Creative Genome")
async def get_creative_genome(
    workspace_id: str,
    project_id: Optional[str] = Query(default=None),
    approved_only: bool = Query(default=True),
    include_ai: bool = Query(default=False),
    provider_id: Optional[str] = Query(default=None),
    objective: str = Query(default="Plan high-consistency multi-channel campaign"),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    profile = await _load_and_build_genome(workspace_id=workspace_id, project_id=project_id, approved_only=approved_only, db=db)
    if include_ai:
        profile = await enrich_genome_with_ai(profile, objective=objective, provider_id=provider_id)
    return APIResponse(data=profile)


@router.post("/genome/synthesize", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Persist Creative Genome Profile Snapshot")
async def synthesize_and_persist_genome(
    req: GenomeSynthesizeRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    profile = await _load_and_build_genome(
        workspace_id=req.workspace_id,
        project_id=req.project_id,
        approved_only=req.approved_only,
        db=db,
    )
    if req.include_ai:
        profile = await enrich_genome_with_ai(profile, objective=req.objective, provider_id=req.provider_id)

    row = (
        await db.execute(
            select(CreativeGenomeProfile)
            .where(CreativeGenomeProfile.workspace_id == req.workspace_id)
            .order_by(desc(CreativeGenomeProfile.updated_at))
            .limit(1)
        )
    ).scalar_one_or_none()
    now_dt = datetime.now(timezone.utc)
    if row is None:
        row = CreativeGenomeProfile(
            id=str(uuid.uuid4()),
            workspace_id=req.workspace_id,
            brand_kit_id=req.brand_kit_id,
            source_project_id=req.project_id,
            name="Workspace Creative Genome",
            approved_only=req.approved_only,
            source_count=int(profile.get("source_count") or 0),
            profile_json=json.dumps(profile),
            last_synthesized_at=now_dt,
            created_by_id=user.user_id,
        )
        db.add(row)
    else:
        row.approved_only = req.approved_only
        row.source_project_id = req.project_id
        row.brand_kit_id = req.brand_kit_id
        row.source_count = int(profile.get("source_count") or 0)
        row.profile_json = json.dumps(profile)
        row.last_synthesized_at = now_dt
    await db.commit()
    return APIResponse(data={"id": row.id, **profile}, message=f"Creative Genome persisted ({row.source_count} source record(s)).")


@router.get("/cross-studio", response_model=APIResponse[Dict[str, Any]], summary="Aggregate Shared Context Across All 15 Studios")
async def get_cross_studio_context(
    workspace_id: str,
    project_id: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    ctx = await build_cross_studio_context(workspace_id=workspace_id, project_id=project_id, db=db)
    return APIResponse(data=ctx)


@router.post("/cross-studio/transfer", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Authorized Cross-Workspace Artifact Handoff")
async def transfer_cross_workspace_artifact(
    req: CrossWorkspaceTransferRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    src_role = await get_user_workspace_role(req.source_workspace_id, user, db)
    dst_role = await get_user_workspace_role(req.target_workspace_id, user, db)
    if src_role not in ("owner", "admin", "editor", "reviewer") or dst_role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions across source and target workspaces.")

    proj_id = (
        await resolve_workspace_project_id(req.target_workspace_id, req.target_project_id, user.user_id, db)
        if req.target_project_id
        else None
    )
    try:
        res = await transfer_artifact_between_workspaces(
            source_workspace_id=req.source_workspace_id,
            target_workspace_id=req.target_workspace_id,
            resource_type=req.resource_type,
            resource_id=req.resource_id,
            user_id=user.user_id,
            target_project_id=proj_id,
            db=db,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return APIResponse(data=res, message=f"Transferred {req.resource_type} safely into target workspace.")
