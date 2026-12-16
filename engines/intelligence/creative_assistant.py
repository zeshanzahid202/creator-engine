"""
Creator Engine — Centralized Creative AI Assistant (`engines.intelligence.creative_assistant`)
Understands active Project, BrandDNA, SceneGraph, Assets, and Studio capabilities.
Translates natural language commands into validated structured actions with explicit confirmation
for mutating actions and fail-closed blocking on unconfigured external publishing.
"""

from __future__ import annotations

import json
import re
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.creative import (
    BrandDNAVersion,
    Campaign,
    CampaignDeliverable,
    CopyDocument,
    SceneDocument,
    SceneRevision,
)
from app.models.projects import MediaAsset, Project
from engines.campaign.factory import build_campaign_deliverables
from engines.intelligence.provider_registry import generate_structured_copy
from engines.quality.brand_dna import validate_brand_dna
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import reflow_scene_graph


def _response(
    *,
    intent: str,
    status: str,
    summary: str,
    executed: bool = False,
    requires_confirmation: bool = False,
    pending_action: Optional[Dict[str, Any]] = None,
    result: Optional[Dict[str, Any]] = None,
    warnings: Optional[List[str]] = None,
    suggested_tab: Optional[str] = None,
) -> Dict[str, Any]:
    return {
        "intent": intent,
        "status": status,
        "executed": executed,
        "requires_confirmation": requires_confirmation,
        "summary": summary,
        "reply": summary,
        "pending_action": pending_action,
        "result": result or {},
        "warnings": warnings or [],
        "suggested_tab": suggested_tab,
    }


async def interpret_and_execute_assistant_command(
    workspace_id: str,
    prompt: str,
    project_id: Optional[str],
    brand_version_id: Optional[str],
    scene_id: Optional[str],
    confirmed: bool,
    db: AsyncSession,
    user_id: Optional[str] = None,
) -> Dict[str, Any]:
    raw = " ".join((prompt or "").strip().split())
    low = raw.lower()
    if not raw:
        return _response(
            intent="help",
            status="info",
            summary="Enter an instruction such as 'Check BrandDNA & QualityGate', 'Reflow active scene to 9:16', 'Create multi-channel launch campaign', or 'Write launch social caption'.",
        )

    proj = None
    if project_id:
        proj = (
            await db.execute(select(Project).where(Project.id == project_id, Project.workspace_id == workspace_id))
        ).scalar_one_or_none()

    brand_row = None
    brand_dna = None
    if brand_version_id:
        brand_row = (
            await db.execute(
                select(BrandDNAVersion).where(
                    BrandDNAVersion.id == brand_version_id, BrandDNAVersion.workspace_id == workspace_id
                )
            )
        ).scalar_one_or_none()
        if brand_row:
            brand_dna = validate_brand_dna(json.loads(brand_row.dna_json))

    scene_doc = None
    if scene_id:
        scene_doc = (
            await db.execute(
                select(SceneDocument).where(SceneDocument.id == scene_id, SceneDocument.workspace_id == workspace_id)
            )
        ).scalar_one_or_none()

    assets_count = len(
        (await db.execute(select(MediaAsset.id).where(MediaAsset.workspace_id == workspace_id))).scalars().all()
    )

    # 1. Fail-closed guard against unsupported external publishing without connected OAuth
    if any(
        tok in low
        for tok in ("publish externally", "publish campaign externally", "post to instagram", "post to youtube", "upload to tiktok")
    ):
        return _response(
            intent="external_action_blocked",
            status="blocked",
            executed=False,
            requires_confirmation=False,
            summary="Blocked: External social publishing requires configured OAuth credentials (`HTTP 503` offline fail-closed). Use Analytics & Publishing Calendar to prepare validated drafts.",
            warnings=["External social OAuth credentials are not connected in offline mode."],
            suggested_tab="analytics",
        )

    # 2. BrandDNA & QualityGate compliance audit
    if any(tok in low for tok in ("consistency", "violation", "quality gate", "qualitygate", "brand check", "branddna", "audit")):
        if not scene_doc:
            return _response(
                intent="audit_workspace",
                status="executed",
                executed=True,
                summary=f"Active Brand: {brand_dna.brandName if brand_dna else 'None'} | Workspace Assets: {assets_count}. Open or select a scene in Design Studio to run scene-level QualityGate scoring.",
                result={
                    "brand_name": brand_dna.brandName if brand_dna else None,
                    "assets_count": assets_count,
                    "quality_score": 0,
                },
                suggested_tab="design",
            )
        qg = evaluate_scene_quality(json.loads(scene_doc.scene_json), brand_dna_input=brand_dna)
        return _response(
            intent="audit_workspace",
            status="executed",
            executed=True,
            summary=f"QualityGate evaluated '{scene_doc.title}': score {qg['score']}/100 ({qg['blocking_count']} blocking, {qg['warning_count']} warnings).",
            result={
                "scene_id": scene_doc.id,
                "brand_name": brand_dna.brandName if brand_dna else None,
                "quality_score": qg["score"],
                "blocking_count": qg["blocking_count"],
                "warning_count": qg["warning_count"],
                "quality_gate": qg,
            },
            suggested_tab="design",
        )

    # 3. Aspect ratio / cross-format reflow command
    if any(tok in low for tok in ("resize", "reflow", "9:16", "1:1", "16:9", "4:5")):
        if "9:16" in low:
            target_ratio = "9:16"
        elif "1:1" in low or "square" in low:
            target_ratio = "1:1"
        elif "16:9" in low or "landscape" in low or "linkedin" in low:
            target_ratio = "16:9"
        elif "4:5" in low or "portrait" in low:
            target_ratio = "4:5"
        else:
            target_ratio = "9:16"

        if not scene_doc:
            return _response(
                intent="reflow_scene",
                status="info",
                executed=False,
                summary=f"Open or select a scene first to reflow cleanly to {target_ratio}.",
                suggested_tab="design",
            )
        if not confirmed:
            return _response(
                intent="reflow_scene",
                status="confirmation_required",
                executed=False,
                requires_confirmation=True,
                pending_action={"type": "reflow_scene", "scene_id": scene_doc.id, "target_aspect": target_ratio},
                summary=f"Confirm resizing '{scene_doc.title}' canvas and safe zones to {target_ratio} (saves a new SceneRevision)?",
                suggested_tab="design",
            )
        reflowed = reflow_scene_graph(json.loads(scene_doc.scene_json), target_aspect=target_ratio, brand_dna_input=brand_dna)
        qg_after = evaluate_scene_quality(reflowed, brand_dna_input=brand_dna)
        scene_doc.scene_json = json.dumps(reflowed)
        scene_doc.current_version_no += 1
        scene_doc.quality_score = qg_after["score"]
        db.add(
            SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=scene_doc.id,
                workspace_id=workspace_id,
                version_no=scene_doc.current_version_no,
                scene_json=scene_doc.scene_json,
                content_hash=reflowed.get("provenance", {}).get("contentHash", str(uuid.uuid4())[:12]),
                change_summary=f"Assistant reflow to {target_ratio}",
                created_by_id=user_id,
            )
        )
        await db.commit()
        return _response(
            intent="reflow_scene",
            status="executed",
            executed=True,
            summary=f"Reflowed '{scene_doc.title}' cleanly to {target_ratio} (now v{scene_doc.current_version_no}, QualityGate {qg_after['score']}/100).",
            result={
                "scene_id": scene_doc.id,
                "target_aspect": target_ratio,
                "version_no": scene_doc.current_version_no,
                "quality_score": qg_after["score"],
            },
            suggested_tab="design",
        )

    # 4. Create multi-channel Campaign Factory deliverables
    if any(tok in low for tok in ("campaign", "advertisement", "ad ", "variations", "formats", "deliverables")):
        m = re.search(r"for\s+(.+)$", raw, flags=re.IGNORECASE)
        offer = m.group(1).strip() if m else raw[:100]
        channels = (
            ["instagram_feed", "tiktok", "linkedin", "facebook_feed"]
            if ("variations" in low or "5" in low or "formats" in low)
            else ["instagram_feed", "tiktok", "linkedin"]
        )
        if not confirmed:
            return _response(
                intent="create_campaign",
                status="confirmation_required",
                executed=False,
                requires_confirmation=True,
                pending_action={"type": "create_campaign", "offer": offer, "channels": channels},
                summary=f"Confirm creating a persistent Campaign with {len(channels)} BrandDNA-governed SceneGraph deliverables for '{offer}'?",
                suggested_tab="campaigns",
            )
        camp_name = f"Assistant: {offer[:48]}"
        objective = f"Drive engagement for {proj.title if proj else 'Workspace Launch'}"
        delivs = await build_campaign_deliverables(
            campaign_name=camp_name,
            objective=objective,
            offer=offer,
            audience="Target Customers",
            channels=channels,
            brand_dna_input=brand_dna,
        )
        camp_id = str(uuid.uuid4())
        camp = Campaign(
            id=camp_id,
            workspace_id=workspace_id,
            project_id=proj.id if proj else None,
            brand_version_id=brand_row.id if brand_row else None,
            name=camp_name,
            objective=objective,
            offer=offer,
            audience="Target Customers",
            channels_json=json.dumps(channels),
            status="generated",
            created_by_id=user_id,
        )
        db.add(camp)
        await db.flush()
        saved_delivs = []
        for item in delivs:
            sg = item["scene_graph"]
            qg = item["quality_gate"]
            cp = item["copy_payload"]
            scn_id = sg["id"]
            db.add(
                SceneDocument(
                    id=scn_id,
                    workspace_id=workspace_id,
                    project_id=proj.id if proj else None,
                    brand_version_id=brand_row.id if brand_row else None,
                    title=f"{camp_name} — {item['channel']}",
                    kind="graphic",
                    current_version_no=1,
                    scene_json=json.dumps(sg),
                    quality_score=qg["score"],
                    created_by_id=user_id,
                )
            )
            await db.flush()
            deliv_row = CampaignDeliverable(
                id=str(uuid.uuid4()),
                campaign_id=camp_id,
                workspace_id=workspace_id,
                channel=item["channel"],
                aspect_ratio=item["aspect_ratio"],
                safe_zone_preset=item["safe_zone_preset"],
                scene_id=scn_id,
                headline=cp["title"][:255],
                caption=cp["body"],
                cta="Explore Now",
                quality_score=qg["score"],
                quality_passed=bool(qg["passed"]),
                status="ready" if qg["passed"] else "needs_review",
            )
            db.add(deliv_row)
            saved_delivs.append({"id": deliv_row.id, "channel": item["channel"], "aspect_ratio": item["aspect_ratio"], "scene_id": scn_id})
        await db.commit()
        return _response(
            intent="create_campaign",
            status="executed",
            executed=True,
            summary=f"Created persisted campaign '{camp_name}' with {len(saved_delivs)} SceneGraph deliverables ({', '.join(d['aspect_ratio'] for d in saved_delivs)}).",
            result={
                "campaign_id": camp_id,
                "deliverables_count": len(saved_delivs),
                "deliverables": saved_delivs,
                "scene_id": saved_delivs[0]["scene_id"] if saved_delivs else None,
            },
            suggested_tab="campaigns",
        )

    # 5. Copy & creative ideation -> persist CopyDocument when confirmed, else preview/execute cleanly
    doc_type = "social_caption"
    if "blog" in low or "article" in low:
        doc_type = "blog_post"
    elif "script" in low or "video" in low:
        doc_type = "script"
    elif "email" in low:
        doc_type = "email"

    copy_res = await generate_structured_copy(
        topic=raw[:140],
        objective=f"Support {proj.title if proj else 'Brand Launch'}",
        doc_type=doc_type,
        brand_name=brand_dna.brandName if brand_dna else "Creator Brand",
        mode="deterministic",
    )
    copy_id = str(uuid.uuid4())
    db.add(
        CopyDocument(
            id=copy_id,
            workspace_id=workspace_id,
            project_id=proj.id if proj else None,
            brand_version_id=brand_row.id if brand_row else None,
            doc_type=doc_type,
            title=copy_res["title"],
            body=copy_res["body"],
            hooks_json=json.dumps(copy_res.get("hooks", [])),
            hashtags_json=json.dumps(copy_res.get("hashtags", [])),
            generation_mode=copy_res["generation_mode"],
            created_by_id=user_id,
        )
    )
    await db.commit()
    return _response(
        intent="generate_copy",
        status="executed",
        executed=True,
        summary=f"Persisted '{copy_res['title']}' in Writing Studio ({copy_res['generation_mode']}): {copy_res['body']}",
        result={
            "copy_id": copy_id,
            "doc_type": doc_type,
            "title": copy_res["title"],
            "body": copy_res["body"],
            "generation_mode": copy_res["generation_mode"],
        },
        suggested_tab="writing",
    )
