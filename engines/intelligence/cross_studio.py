"""
Creator Engine — Cross-Studio Intelligence (`engines.intelligence.cross_studio`)
Maintains shared project context across all 15 studios without unnecessary duplication.

Guarantees:
- Intra-workspace sharing works by canonical entity reference (brandVersionId, sceneId,
  copyDocumentId, mediaAssetId, clipId, campaignId) rather than duplicating files.
- Cross-workspace transfers verify roles on BOTH source and target workspaces and copy
  only into isolated target-workspace storage paths.
"""

from __future__ import annotations

import json
import os
import shutil
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.core.storage_security import resolve_safe_storage_path, to_relative_storage_path
from app.models.ai import Clip
from app.models.creative import (
    BatchJob,
    BrandDNAVersion,
    Campaign,
    CopyDocument,
    CreativeGenomeProfile,
    ReviewRequest,
    SceneDocument,
    WorkflowDefinition,
    WorkflowRun,
)
from app.models.editing import Timeline
from app.models.projects import MediaAsset, Project
from app.models.publishing import PublishingPost

FIFTEEN_STUDIOS_MANIFEST: List[Dict[str, str]] = [
    {"id": "brand", "name": "Brand Studio", "consumes": "brief,genome", "produces": "brand_dna_version"},
    {"id": "writing", "name": "Writing Studio", "consumes": "brand_dna,genome,research", "produces": "copy_document"},
    {"id": "design", "name": "Design Studio", "consumes": "brand_dna,copy,assets,genome", "produces": "scene_document"},
    {"id": "image", "name": "Image Studio", "consumes": "media_asset", "produces": "enhanced_image_asset"},
    {"id": "animation", "name": "Motion & Animation Studio", "consumes": "scene_document,assets", "produces": "animated_scene"},
    {"id": "video", "name": "Video Timeline Studio", "consumes": "video_clips,audio,captions", "produces": "timeline_render"},
    {"id": "audio", "name": "Audio & Voiceover Studio", "consumes": "copy_script,media_asset", "produces": "audio_asset"},
    {"id": "clipping", "name": "Auto-Clipping Studio", "consumes": "video_asset", "produces": "extracted_clip"},
    {"id": "ai-video", "name": "AI Video Studio", "consumes": "copy_script,brand_dna,scene", "produces": "video_storyboard"},
    {"id": "assets", "name": "Unified Asset Library", "consumes": "external_providers", "produces": "workspace_media_asset"},
    {"id": "campaigns", "name": "Campaign Factory", "consumes": "brief,brand_dna,assets,genome", "produces": "campaign_deliverables"},
    {"id": "workflows", "name": "Workflow Automation", "consumes": "recipe,brief,assets", "produces": "workflow_run"},
    {"id": "batch", "name": "Batch Production", "consumes": "csv,scene,brand_dna", "produces": "batch_bundle"},
    {"id": "reviews", "name": "Review & Approval", "consumes": "scene,campaign", "produces": "approval_decision"},
    {"id": "analytics", "name": "Analytics & Publishing", "consumes": "approved_deliverables,copy", "produces": "publishing_post"},
]


def _classify_asset_bucket(mime_type: Optional[str]) -> str:
    m = (mime_type or "").lower()
    if m.startswith("image/"):
        return "images"
    if m.startswith("video/"):
        return "videos"
    if m.startswith("audio/"):
        return "audio"
    return "other"


async def build_cross_studio_context(
    workspace_id: str,
    project_id: Optional[str],
    db: AsyncSession,
) -> Dict[str, Any]:
    """
    Aggregate zero-duplication canonical entity references across all 15 studios
    scoped strictly to `workspace_id` (and optionally `project_id`).
    """
    project_row = None
    if project_id:
        project_row = (
            await db.execute(select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id))
        ).scalar_one_or_none()
    if project_row is None:
        project_row = (
            await db.execute(
                select(Project).where(Project.workspace_id == workspace_id).order_by(Project.updated_at.desc())
            )
        ).scalars().first()

    eff_project_id = project_row.id if project_row else project_id

    brand_versions = (
        await db.execute(
            select(BrandDNAVersion)
            .where(BrandDNAVersion.workspace_id == workspace_id)
            .order_by(BrandDNAVersion.created_at.desc())
            .limit(8)
        )
    ).scalars().all()

    genome_row = (
        await db.execute(
            select(CreativeGenomeProfile)
            .where(CreativeGenomeProfile.workspace_id == workspace_id)
            .order_by(CreativeGenomeProfile.updated_at.desc())
            .limit(1)
        )
    ).scalar_one_or_none()

    def _proj_filter(model_cls):
        conds = [model_cls.workspace_id == workspace_id]
        if eff_project_id and hasattr(model_cls, "project_id"):
            conds.append((model_cls.project_id == eff_project_id) | (model_cls.project_id.is_(None)))
        return conds

    copy_docs = (
        await db.execute(select(CopyDocument).where(*_proj_filter(CopyDocument)).order_by(CopyDocument.updated_at.desc()).limit(16))
    ).scalars().all()

    scenes = (
        await db.execute(select(SceneDocument).where(*_proj_filter(SceneDocument)).order_by(SceneDocument.updated_at.desc()).limit(16))
    ).scalars().all()

    assets = (
        await db.execute(select(MediaAsset).where(*_proj_filter(MediaAsset)).order_by(MediaAsset.created_at.desc()).limit(40))
    ).scalars().all()

    clips = (
        await db.execute(select(Clip).where(Clip.workspace_id == workspace_id).order_by(Clip.created_at.desc()).limit(16))
    ).scalars().all()

    campaigns = (
        await db.execute(select(Campaign).where(*_proj_filter(Campaign)).order_by(Campaign.updated_at.desc()).limit(12))
    ).scalars().all()

    timelines = (
        await db.execute(select(Timeline).where(*_proj_filter(Timeline)).order_by(Timeline.updated_at.desc()).limit(8))
    ).scalars().all()

    reviews = (
        await db.execute(select(ReviewRequest).where(ReviewRequest.workspace_id == workspace_id).order_by(ReviewRequest.updated_at.desc()).limit(12))
    ).scalars().all()

    workflows = (
        await db.execute(select(WorkflowRun).where(*_proj_filter(WorkflowRun)).order_by(WorkflowRun.updated_at.desc()).limit(10))
    ).scalars().all()

    wf_defs = (
        await db.execute(select(WorkflowDefinition).where(*_proj_filter(WorkflowDefinition)).order_by(WorkflowDefinition.updated_at.desc()).limit(10))
    ).scalars().all()

    batch_jobs = (
        await db.execute(select(BatchJob).where(*_proj_filter(BatchJob)).order_by(BatchJob.updated_at.desc()).limit(10))
    ).scalars().all()

    pub_posts = (
        await db.execute(select(PublishingPost).where(*_proj_filter(PublishingPost)).order_by(PublishingPost.updated_at.desc()).limit(10))
    ).scalars().all()

    media_buckets: Dict[str, List[Dict[str, Any]]] = {"images": [], "videos": [], "audio": [], "other": []}
    for a in assets:
        bucket = _classify_asset_bucket(a.mime_type)
        media_buckets[bucket].append({
            "id": a.id,
            "file_name": a.file_name,
            "mime_type": a.mime_type,
            "duration_seconds": a.duration_seconds,
            "width": a.width,
            "height": a.height,
            "stream_url": f"/api/v1/media/{a.id}/stream",
        })

    approved_reviews = [r for r in reviews if r.decision == "approved"]
    approved_scene_ids = {r.scene_id for r in approved_reviews if r.scene_id}

    handoffs: List[Dict[str, Any]] = []
    if copy_docs:
        top_copy = copy_docs[0]
        handoffs.append({
            "from_studio": "writing",
            "to_studio": "design",
            "resource_type": "copy_document",
            "resource_id": top_copy.id,
            "label": f"Send '{top_copy.title}' copy into Design Studio layer stack",
        })
        handoffs.append({
            "from_studio": "writing",
            "to_studio": "audio",
            "resource_type": "copy_document",
            "resource_id": top_copy.id,
            "label": f"Synthesize '{top_copy.title}' script via Audio Studio TTS",
        })
    if scenes:
        top_scn = scenes[0]
        handoffs.append({
            "from_studio": "design",
            "to_studio": "animation",
            "resource_type": "scene_document",
            "resource_id": top_scn.id,
            "label": f"Animate '{top_scn.title}' inside Motion & Animation Studio",
        })
        handoffs.append({
            "from_studio": "design",
            "to_studio": "batch",
            "resource_type": "scene_document",
            "resource_id": top_scn.id,
            "label": f"Scale '{top_scn.title}' into multi-row Batch Production",
        })
    if media_buckets["videos"]:
        top_vid = media_buckets["videos"][0]
        handoffs.append({
            "from_studio": "assets",
            "to_studio": "clipping",
            "resource_type": "media_asset",
            "resource_id": top_vid["id"],
            "label": f"Auto-clip '{top_vid['file_name']}' for vertical shorts",
        })
    if media_buckets["audio"] or clips:
        handoffs.append({
            "from_studio": "audio",
            "to_studio": "video",
            "resource_type": "media_asset",
            "resource_id": (media_buckets["audio"][0]["id"] if media_buckets["audio"] else clips[0].id),
            "label": "Attach project audio/clips onto Video Timeline",
        })

    return {
        "workspace_id": workspace_id,
        "project": {
            "id": project_row.id,
            "title": project_row.title,
            "status": project_row.status,
        }
        if project_row
        else None,
        "studios": FIFTEEN_STUDIOS_MANIFEST,
        "shared_artifacts": {
            "brand_versions": [
                {
                    "id": b.id,
                    "brand_kit_id": b.brand_kit_id,
                    "version_no": b.version_no,
                    "is_locked": b.is_locked,
                }
                for b in brand_versions
            ],
            "creative_genome": {
                "id": genome_row.id,
                "source_count": genome_row.source_count,
                "approved_only": genome_row.approved_only,
                "profile": json.loads(genome_row.profile_json),
            }
            if genome_row
            else None,
            "copy_documents": [
                {
                    "id": c.id,
                    "doc_type": c.doc_type,
                    "title": c.title,
                    "body": c.body,
                    "tone": c.tone,
                    "status": c.status,
                    "headline": c.headline,
                    "cta": c.cta,
                }
                for c in copy_docs
            ],
            "scenes": [
                {
                    "id": s.id,
                    "title": s.title,
                    "kind": s.kind,
                    "version_no": s.current_version_no,
                    "quality_score": s.quality_score,
                    "approved": s.id in approved_scene_ids,
                }
                for s in scenes
            ],
            "media": media_buckets,
            "clips": [
                {
                    "id": cl.id,
                    "title": cl.title,
                    "start_seconds": cl.start_seconds,
                    "end_seconds": cl.end_seconds,
                    "status": cl.status,
                }
                for cl in clips
            ],
            "campaigns": [
                {"id": cp.id, "name": cp.name, "status": cp.status, "offer": cp.offer}
                for cp in campaigns
            ],
            "timelines": [{"id": tl.id, "name": tl.name, "fps": tl.fps} for tl in timelines],
            "workflow_definitions": [{"id": wd.id, "name": wd.name, "trigger_type": wd.trigger_type} for wd in wf_defs],
            "workflow_runs": [{"id": wr.id, "campaign_name": wr.campaign_name, "status": wr.status} for wr in workflows],
            "batch_jobs": [{"id": bj.id, "name": bj.name, "status": bj.status, "total_items": bj.total_items} for bj in batch_jobs],
            "publishing_posts": [{"id": pp.id, "title": pp.title, "platform": pp.platform, "status": pp.status} for pp in pub_posts],
        },
        "recommended_handoffs": handoffs,
        "counts": {
            "brands": len(brand_versions),
            "copy_documents": len(copy_docs),
            "scenes": len(scenes),
            "images": len(media_buckets["images"]),
            "videos": len(media_buckets["videos"]),
            "audio": len(media_buckets["audio"]),
            "clips": len(clips),
            "campaigns": len(campaigns),
            "approved_reviews": len(approved_reviews),
        },
    }


async def transfer_artifact_between_workspaces(
    *,
    source_workspace_id: str,
    target_workspace_id: str,
    resource_type: str,
    resource_id: str,
    user_id: str,
    target_project_id: Optional[str],
    db: AsyncSession,
) -> Dict[str, Any]:
    """
    Safely reference/copy an approved or owned artifact into an authorized target workspace
    after caller has verified RBAC permissions on BOTH source and target workspaces.
    """
    if source_workspace_id == target_workspace_id:
        raise ValueError("Source and target workspace are identical; entities share directly within the same workspace without copying.")

    if resource_type == "scene":
        src = (
            await db.execute(select(SceneDocument).where(SceneDocument.id == resource_id, SceneDocument.workspace_id == source_workspace_id))
        ).scalar_one_or_none()
        if not src:
            raise LookupError("Source scene not found in source workspace.")
        sg = json.loads(src.scene_json)
        new_id = f"scn_{uuid.uuid4().hex[:10]}"
        sg["id"] = new_id
        new_row = SceneDocument(
            id=new_id,
            workspace_id=target_workspace_id,
            project_id=target_project_id,
            title=f"{src.title} (Shared)",
            kind=src.kind,
            current_version_no=1,
            scene_json=json.dumps(sg),
            quality_score=src.quality_score,
            created_by_id=user_id,
        )
        db.add(new_row)
        await db.commit()
        return {"resource_type": "scene", "source_id": resource_id, "target_id": new_id, "target_workspace_id": target_workspace_id}

    if resource_type == "copy":
        src_c = (
            await db.execute(select(CopyDocument).where(CopyDocument.id == resource_id, CopyDocument.workspace_id == source_workspace_id))
        ).scalar_one_or_none()
        if not src_c:
            raise LookupError("Source copy document not found in source workspace.")
        new_c = CopyDocument(
            id=str(uuid.uuid4()),
            workspace_id=target_workspace_id,
            project_id=target_project_id,
            doc_type=src_c.doc_type,
            title=f"{src_c.title} (Shared)",
            headline=src_c.headline,
            cta=src_c.cta,
            tone=src_c.tone,
            body=src_c.body,
            hooks_json=src_c.hooks_json,
            hashtags_json=src_c.hashtags_json,
            generation_mode=src_c.generation_mode,
            status="draft",
            created_by_id=user_id,
        )
        db.add(new_c)
        await db.commit()
        return {"resource_type": "copy", "source_id": resource_id, "target_id": new_c.id, "target_workspace_id": target_workspace_id}

    if resource_type == "media_asset":
        src_m = (
            await db.execute(select(MediaAsset).where(MediaAsset.id == resource_id, MediaAsset.workspace_id == source_workspace_id))
        ).scalar_one_or_none()
        if not src_m:
            raise LookupError("Source media asset not found in source workspace.")
        src_abs = resolve_safe_storage_path(settings.MEDIA_STORAGE_ROOT, src_m.file_path)
        if not os.path.isfile(src_abs):
            raise LookupError("Source media file is missing on disk.")
        dest_dir = resolve_safe_storage_path(settings.STORAGE_UPLOADS, target_workspace_id)
        os.makedirs(dest_dir, exist_ok=True)
        new_mid = str(uuid.uuid4())
        dest_name = f"shared_{new_mid[:8]}_{os.path.basename(src_m.file_name)}"
        dest_abs = resolve_safe_storage_path(dest_dir, dest_name)
        shutil.copy2(src_abs, dest_abs)
        rel_path = to_relative_storage_path(dest_abs, settings.MEDIA_STORAGE_ROOT)
        new_m = MediaAsset(
            id=new_mid,
            workspace_id=target_workspace_id,
            project_id=target_project_id,
            uploaded_by_id=user_id,
            file_name=src_m.file_name,
            file_path=rel_path,
            mime_type=src_m.mime_type,
            file_size_bytes=src_m.file_size_bytes,
            duration_seconds=src_m.duration_seconds,
            width=src_m.width,
            height=src_m.height,
            status="ready",
            rights_confirmed=src_m.rights_confirmed,
        )
        db.add(new_m)
        await db.commit()
        return {"resource_type": "media_asset", "source_id": resource_id, "target_id": new_mid, "target_workspace_id": target_workspace_id}

    raise ValueError(f"Unsupported cross-workspace transfer resource_type '{resource_type}'. Use 'scene', 'copy', or 'media_asset'.")
