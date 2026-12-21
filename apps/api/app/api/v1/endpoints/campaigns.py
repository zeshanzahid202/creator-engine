"""
Creator Engine — Campaign Factory & Batch Export Package Endpoints (`/api/v1/campaigns`)
"""

import json
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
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
from app.models.creative import (
    BrandDNAVersion,
    Campaign,
    CampaignDeliverable,
    CopyDocument,
    SceneDocument,
    SceneRevision,
)
from app.models.editing import Export
from app.models.projects import MediaAsset, Project
from app.schemas.common import APIResponse
from engines.campaign.factory import build_campaign_deliverables
from engines.quality.brand_dna import validate_brand_dna
from engines.rendering.creative_renderer import (
    build_creative_zip_package,
    render_scene_raster,
    render_scene_to_pdf,
    render_scene_to_svg,
)

router = APIRouter()


class CampaignCreateRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    brand_version_id: Optional[str] = None
    name: str = Field(..., min_length=2, max_length=255)
    objective: str = Field(..., min_length=2, max_length=500)
    offer: str = Field(..., min_length=2, max_length=300)
    audience: str = Field(default="B2B Teams & Creators", min_length=2, max_length=200)
    channels: List[str] = Field(default_factory=lambda: ["instagram_feed", "tiktok", "linkedin"])
    template_id: str = "tpl_product_launch"
    cta: str = "Explore Now"
    language: str = "en"
    generation_mode: str = "deterministic"
    hero_asset_id: Optional[str] = None


def _serialize_campaign(c: Campaign, deliverables: List[CampaignDeliverable]) -> Dict[str, Any]:
    return {
        "id": c.id,
        "workspace_id": c.workspace_id,
        "project_id": c.project_id,
        "brand_version_id": c.brand_version_id,
        "name": c.name,
        "objective": c.objective,
        "offer": c.offer,
        "audience": c.audience,
        "channels": json.loads(c.channels_json or "[]"),
        "status": c.status,
        "deliverables": [
            {
                "id": d.id,
                "channel": d.channel,
                "aspect_ratio": d.aspect_ratio,
                "safe_zone_preset": d.safe_zone_preset,
                "scene_id": d.scene_id,
                "copy_document_id": d.copy_document_id,
                "headline": d.headline,
                "caption": d.caption,
                "cta": d.cta,
                "quality_score": d.quality_score,
                "quality_passed": d.quality_passed,
                "status": d.status,
            }
            for d in deliverables
        ],
        "created_at": c.created_at,
        "updated_at": c.updated_at,
    }


@router.get("/", response_model=APIResponse[List[Dict[str, Any]]], summary="List Workspace Campaigns")
async def list_campaigns(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    rows = (
        await db.execute(
            select(Campaign)
            .where(Campaign.workspace_id == workspace_id)
            .order_by(desc(Campaign.updated_at))
        )
    ).scalars().all()
    if not rows:
        return APIResponse(data=[])
    deliv_rows = (
        await db.execute(
            select(CampaignDeliverable).where(CampaignDeliverable.workspace_id == workspace_id)
        )
    ).scalars().all()
    by_camp: Dict[str, List[CampaignDeliverable]] = {}
    for d in deliv_rows:
        by_camp.setdefault(d.campaign_id, []).append(d)
    return APIResponse(data=[_serialize_campaign(c, by_camp.get(c.id, [])) for c in rows])


@router.post("/", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Generate Persistent Campaign Package from BrandDNA & Brief")
async def create_campaign_factory(
    req: CampaignCreateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to generate campaigns.")

    if req.project_id:
        proj = (await db.execute(select(Project).where(Project.id == req.project_id))).scalar_one_or_none()
        if not proj or proj.workspace_id != req.workspace_id:
            raise HTTPException(status_code=403, detail="Project does not belong to workspace.")

    brand_dna = None
    if req.brand_version_id:
        bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == req.brand_version_id))).scalar_one_or_none()
        if not bv or bv.workspace_id != req.workspace_id:
            raise HTTPException(status_code=404, detail="Referenced BrandDNA version not found.")
        brand_dna = validate_brand_dna(json.loads(bv.dna_json))

    resolved_hero_ref: Optional[str] = None
    if req.hero_asset_id:
        clean_hero = req.hero_asset_id.replace("asset://", "")
        hero_row = (
            await db.execute(
                select(MediaAsset).where(MediaAsset.workspace_id == req.workspace_id, MediaAsset.id == clean_hero)
            )
        ).scalar_one_or_none()
        if not hero_row:
            raise HTTPException(status_code=404, detail="Referenced hero_asset_id not found in workspace.")
        resolved_hero_ref = f"asset://{hero_row.id}"

    built_items = await build_campaign_deliverables(
        campaign_name=req.name,
        objective=req.objective,
        offer=req.offer,
        audience=req.audience,
        channels=req.channels,
        brand_dna_input=brand_dna,
        template_id=req.template_id,
        cta=req.cta,
        language=req.language,
        generation_mode=req.generation_mode,
        hero_asset_id=resolved_hero_ref,
    )

    camp_id = str(uuid.uuid4())
    camp = Campaign(
        id=camp_id,
        workspace_id=req.workspace_id,
        project_id=req.project_id,
        brand_version_id=req.brand_version_id,
        name=req.name.strip(),
        objective=req.objective.strip(),
        offer=req.offer.strip(),
        audience=req.audience.strip(),
        channels_json=json.dumps(req.channels),
        status="generated",
        created_by_id=user.user_id,
    )
    db.add(camp)
    await db.flush()

    created_deliverables: List[CampaignDeliverable] = []
    for item in built_items:
        sg = item["scene_graph"]
        qg = item["quality_gate"]
        cp = item["copy_payload"]

        scene_id = sg["id"]
        scene_doc = SceneDocument(
            id=scene_id,
            workspace_id=req.workspace_id,
            project_id=req.project_id,
            brand_version_id=req.brand_version_id,
            title=f"{req.name} — {item['channel']}",
            kind="graphic",
            current_version_no=1,
            scene_json=json.dumps(sg),
            quality_score=qg["score"],
            created_by_id=user.user_id,
        )
        db.add(scene_doc)
        db.add(
            SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=scene_id,
                workspace_id=req.workspace_id,
                version_no=1,
                scene_json=scene_doc.scene_json,
                content_hash=sg["provenance"]["contentHash"],
                change_summary=f"Campaign Factory generated ({item['channel']})",
                created_by_id=user.user_id,
            )
        )

        copy_id = str(uuid.uuid4())
        copy_doc = CopyDocument(
            id=copy_id,
            workspace_id=req.workspace_id,
            project_id=req.project_id,
            brand_version_id=req.brand_version_id,
            doc_type=item["channel"],
            title=cp["title"],
            body=cp["body"],
            hooks_json=json.dumps(cp["hooks"]),
            hashtags_json=json.dumps(cp["hashtags"]),
            compliance_json=json.dumps({"quality_score": qg["score"], "passed": qg["passed"]}),
            generation_mode=cp["generation_mode"],
            created_by_id=user.user_id,
        )
        db.add(copy_doc)
        await db.flush()

        deliv = CampaignDeliverable(
            id=str(uuid.uuid4()),
            campaign_id=camp_id,
            workspace_id=req.workspace_id,
            channel=item["channel"],
            aspect_ratio=item["aspect_ratio"],
            safe_zone_preset=item["safe_zone_preset"],
            scene_id=scene_id,
            copy_document_id=copy_id,
            headline=item["headline"],
            caption=item["caption"],
            cta=item["cta"],
            quality_score=qg["score"],
            quality_passed=qg["passed"],
            status="ready" if qg["passed"] else "needs_review",
        )
        db.add(deliv)
        created_deliverables.append(deliv)

    await db.commit()
    await db.refresh(camp)
    return APIResponse(
        data=_serialize_campaign(camp, created_deliverables),
        message=f"Generated {len(created_deliverables)} multi-format deliverables.",
    )


@router.post("/{campaign_id}/export-zip", response_model=APIResponse[Dict[str, Any]], summary="Batch Render All Campaign Deliverables Into Verified ZIP Package")
async def export_campaign_package_zip(
    campaign_id: str,
    include_project_media: bool = Query(False),
    media_asset_ids: Optional[List[str]] = Query(None),
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.api.v1.endpoints.scenes import _resolve_scene_asset_paths

    camp = (await db.execute(select(Campaign).where(Campaign.id == campaign_id))).scalar_one_or_none()
    if not camp:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    role = await get_user_workspace_role(camp.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    delivs = (
        await db.execute(select(CampaignDeliverable).where(CampaignDeliverable.campaign_id == campaign_id))
    ).scalars().all()
    if not delivs:
        raise HTTPException(status_code=400, detail="Campaign has no deliverables to export.")

    brand_dna = None
    if camp.brand_version_id:
        bv = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.id == camp.brand_version_id))).scalar_one_or_none()
        if bv:
            brand_dna = validate_brand_dna(json.loads(bv.dna_json))

    batch_id = uuid.uuid4().hex[:8]
    out_dir = resolve_safe_storage_path(
        settings.STORAGE_EXPORTS,
        os.path.join(camp.workspace_id, f"campaign_{camp.id}_{batch_id}"),
    )
    os.makedirs(out_dir, exist_ok=True)

    package_files: Dict[str, str] = {}
    manifest_delivs: List[Dict[str, Any]] = []

    for d in delivs:
        if not d.scene_id:
            continue
        scn = (await db.execute(select(SceneDocument).where(SceneDocument.id == d.scene_id))).scalar_one_or_none()
        if not scn:
            continue
        sg = json.loads(scn.scene_json)
        asset_paths = await _resolve_scene_asset_paths(sg, camp.workspace_id, db)
        prefix = f"{d.channel}_{d.aspect_ratio.replace(':', 'x')}"

        png_path = resolve_safe_storage_path(out_dir, f"{prefix}.png")
        svg_path = resolve_safe_storage_path(out_dir, f"{prefix}.svg")
        pdf_path = resolve_safe_storage_path(out_dir, f"{prefix}.pdf")
        copy_path = resolve_safe_storage_path(out_dir, f"{prefix}_copy.md")

        render_scene_raster(sg, png_path, image_format="png", brand_dna_input=brand_dna, asset_paths=asset_paths)
        render_scene_to_svg(sg, svg_path, brand_dna_input=brand_dna)
        render_scene_to_pdf(sg, pdf_path, brand_dna_input=brand_dna)
        with open(copy_path, "w", encoding="utf-8") as cf:
            cf.write(f"# {d.channel} ({d.aspect_ratio})\n\n**Headline:** {d.headline}\n\n{d.caption}\n\n**CTA:** {d.cta}\n")

        package_files[f"{prefix}/design.png"] = png_path
        package_files[f"{prefix}/design.svg"] = svg_path
        package_files[f"{prefix}/design.pdf"] = pdf_path
        package_files[f"{prefix}/copy.md"] = copy_path
        manifest_delivs.append(
            {
                "channel": d.channel,
                "aspect_ratio": d.aspect_ratio,
                "quality_score": d.quality_score,
                "quality_passed": d.quality_passed,
            }
        )

    attached_media: List[Dict[str, Any]] = []
    if media_asset_ids or (include_project_media and camp.project_id):
        media_stmt = select(MediaAsset).where(MediaAsset.workspace_id == camp.workspace_id)
        if media_asset_ids:
            clean_mids = [m.replace("asset://", "") for m in media_asset_ids]
            media_stmt = media_stmt.where(MediaAsset.id.in_(clean_mids))
        else:
            media_stmt = media_stmt.where(
                MediaAsset.project_id == camp.project_id,
                MediaAsset.source_type.in_(
                    ("generated_voiceover", "generated_audio_mix", "generated_timeline", "generated_animation")
                ),
            )
        for m in (await db.execute(media_stmt)).scalars().all():
            try:
                safe_m = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, m.file_path)
            except ValueError:
                continue
            if os.path.isfile(safe_m):
                arc = f"media/{m.file_name}"
                package_files[arc] = safe_m
                attached_media.append({
                    "asset_id": m.id,
                    "file_name": m.file_name,
                    "media_type": m.media_type,
                    "source_type": m.source_type,
                    "archive_path": arc,
                })

    zip_name = f"campaign_{camp.id[:8]}_{batch_id}.zip"
    zip_path = resolve_safe_storage_path(out_dir, zip_name)
    zip_meta = build_creative_zip_package(
        output_path=zip_path,
        files=package_files,
        manifest={
            "campaignId": camp.id,
            "campaignName": camp.name,
            "brandVersionId": camp.brand_version_id,
            "generationMode": "deterministic",
            "provenance": {
                "brandVersionId": camp.brand_version_id,
                "projectId": camp.project_id,
                "channels": json.loads(camp.channels_json or "[]"),
                "audience": camp.audience,
            },
            "licenseNotices": [
                "Deterministic Creator Engine templates and generated deliverables are cleared for workspace commercial use.",
                "Any attached workspace or stock media retains its original source license.",
            ],
            "deliverables": manifest_delivs,
            "attachedMedia": attached_media,
        },
    )

    exp_id = str(uuid.uuid4())
    resolved_project_id = await resolve_workspace_project_id(camp.workspace_id, camp.project_id, user.user_id, db)
    db.add(
        Export(
            id=exp_id,
            workspace_id=camp.workspace_id,
            project_id=resolved_project_id,
            file_name=zip_name,
            file_path=zip_path.replace("\\", "/"),
            file_size_bytes=zip_meta["file_size_bytes"],
            target_platform="campaign_package_zip",
            download_url=f"/api/v1/scenes/exports/{exp_id}/download",
        )
    )
    camp.status = "exported"
    await db.commit()

    return APIResponse(
        data={
            "export_id": exp_id,
            "file_name": zip_name,
            "file_size_bytes": zip_meta["file_size_bytes"],
            "sha256": zip_meta["sha256"],
            "entry_count": zip_meta["entry_count"],
            "download_url": f"/api/v1/scenes/exports/{exp_id}/download",
        },
        message="Campaign creative package ZIP generated and verified.",
    )
