"""
Creator Engine — Universal AI Creative Copilot (`engines.intelligence.creative_assistant`)
Contextual assistant accessible across all compatible studios supporting all 10 capabilities:
1. Natural-language editing commands (headline/subtext/CTA/color/layout edits + 8-format reflow)
2. Creative recommendations (grounded in Creative Genome + BrandDNA)
3. Content generation (social copy, ad copy, scripts, blogs, emails)
4. Design suggestions (layout hierarchy, contrast, readability, safe zone guidance)
5. Brand consistency checks (Visual Quality Intelligence across all 9 checks + BrandDNA)
6. Asset recommendations (queries workspace MediaAssets + TypeVault typography)
7. Campaign planning (11-stage Campaign Factory deliverables)
8. Translation (live AI translation when configured; honest structured localization plan otherwise)
9. Script improvement (hook tightening, pacing, CTA enhancement)
10. Workflow creation (generates & persists reusable visual DAG WorkflowDefinition)

All mutating or destructive changes require explicit `confirmed=True` user approval,
and optional live AI calls strictly preserve Free-Only / Local-Only / Offline guarantees.
"""

from __future__ import annotations

import copy
import json
import re
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import BrandKit
from app.models.creative import (
    BrandDNAVersion,
    Campaign,
    CampaignDeliverable,
    CopyDocument,
    CreativeGenomeProfile,
    ReviewRequest,
    SceneDocument,
    SceneRevision,
    WorkflowDefinition,
)
from app.models.projects import MediaAsset, Project
from engines.campaign.factory import build_campaign_pipeline
from engines.campaign.workflow_engine import get_workflow_recipes
from engines.intelligence.creative_genome import synthesize_creative_genome
from engines.intelligence.external_providers import external_provider_registry
from engines.intelligence.provider_registry import generate_structured_copy
from engines.quality.brand_dna import validate_brand_dna
from engines.quality.quality_gate import apply_quality_auto_fixes, evaluate_scene_quality
from engines.reflow.reflow_solver import compute_scene_hash, reflow_scene_graph
from engines.shared_contracts import ADAPTIVE_FORMAT_PROFILES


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
    studio_context: Optional[str] = None,
    capabilities_used: Optional[List[str]] = None,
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
        "studio_context": studio_context or "design",
        "capabilities_used": capabilities_used or [],
    }


def _detect_format_from_text(low: str) -> tuple[str, Optional[str]]:
    if "thumbnail" in low or "youtube cover" in low:
        return ("16:9", "youtube_thumbnail")
    if "presentation" in low or "slide" in low:
        return ("16:9", "presentation_slide")
    if "landscape ad" in low or "1.91" in low:
        return ("1.91:1", "landscape_ad")
    if "reel" in low or "tiktok" in low or "short" in low:
        return ("9:16", "reel")
    if "story" in low or "9:16" in low:
        return ("9:16", "story")
    if "portrait" in low or "4:5" in low:
        return ("4:5", "portrait_post")
    if "square" in low or "1:1" in low:
        return ("1:1", "square_post")
    if "16:9" in low or "landscape" in low or "linkedin" in low:
        return ("16:9", "presentation_slide")
    return ("9:16", "story")


async def interpret_and_execute_assistant_command(
    workspace_id: str,
    prompt: str,
    project_id: Optional[str],
    brand_version_id: Optional[str],
    scene_id: Optional[str],
    confirmed: bool,
    db: AsyncSession,
    user_id: Optional[str] = None,
    studio_context: str = "design",
    use_live_ai: bool = False,
    provider_id: Optional[str] = None,
    messages: Optional[List[Dict[str, str]]] = None,
) -> Dict[str, Any]:
    raw = " ".join((prompt or "").strip().split())
    low = raw.lower()
    if not raw:
        return _response(
            intent="help",
            status="info",
            studio_context=studio_context,
            summary=(
                "Ask the Creative Copilot to edit scenes, reflow to 8 adaptive formats, check Visual Quality & BrandDNA, "
                "recommend Creative Genome & assets, plan a 11-stage campaign, improve scripts, translate copy, or build a workflow."
            ),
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
    if brand_row is None:
        brand_row = (
            await db.execute(
                select(BrandDNAVersion)
                .where(BrandDNAVersion.workspace_id == workspace_id)
                .order_by(BrandDNAVersion.created_at.desc())
                .limit(1)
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

    assets = (
        await db.execute(
            select(MediaAsset).where(MediaAsset.workspace_id == workspace_id).order_by(MediaAsset.created_at.desc()).limit(25)
        )
    ).scalars().all()
    assets_count = len(assets)

    copy_docs = (
        await db.execute(
            select(CopyDocument).where(CopyDocument.workspace_id == workspace_id).order_by(CopyDocument.updated_at.desc()).limit(10)
        )
    ).scalars().all()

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
            studio_context=studio_context,
            summary="Blocked: External social publishing requires configured OAuth credentials (`HTTP 503` offline fail-closed). Use Analytics & Publishing Calendar to prepare validated drafts.",
            warnings=["External social OAuth credentials are not connected in offline mode."],
            suggested_tab="analytics",
        )

    # 2. BrandDNA & Visual Quality Intelligence audit (+ optional auto-fix confirmation)
    if any(tok in low for tok in ("consistency", "violation", "quality gate", "qualitygate", "brand check", "branddna", "audit", "fix quality", "auto fix", "auto-fix")):
        wants_fix = any(tok in low for tok in ("fix quality", "auto fix", "auto-fix", "repair", "resolve violations"))
        if not scene_doc:
            return _response(
                intent="audit_workspace",
                status="executed",
                executed=True,
                studio_context=studio_context,
                capabilities_used=["brand_consistency_check"],
                summary=f"Active Brand: {brand_dna.brandName if brand_dna else 'None'} | Workspace Assets: {assets_count}. Open or select a scene in Design Studio to run scene-level QualityGate scoring.",
                result={
                    "brand_name": brand_dna.brandName if brand_dna else None,
                    "assets_count": assets_count,
                    "quality_score": 0,
                },
                suggested_tab="design",
            )
        qg = evaluate_scene_quality(json.loads(scene_doc.scene_json), brand_dna_input=brand_dna)
        if wants_fix:
            if not confirmed:
                preview = apply_quality_auto_fixes(json.loads(scene_doc.scene_json), brand_dna_input=brand_dna, preview_only=True)
                return _response(
                    intent="auto_fix_quality",
                    status="confirmation_required",
                    executed=False,
                    requires_confirmation=True,
                    studio_context=studio_context,
                    capabilities_used=["brand_consistency_check", "natural_language_editing"],
                    pending_action={"type": "auto_fix_quality", "scene_id": scene_doc.id, "predicted_score": preview["after"]["score"]},
                    summary=f"Confirm applying QualityGate fixes to '{scene_doc.title}' (score {preview['before']['score']} -> {preview['after']['score']}/100)?",
                    result={"preview": preview},
                    suggested_tab="design",
                )
            applied = apply_quality_auto_fixes(json.loads(scene_doc.scene_json), brand_dna_input=brand_dna, preview_only=False)
            scene_doc.scene_json = json.dumps(applied["scene"])
            scene_doc.current_version_no += 1
            scene_doc.quality_score = applied["after"]["score"]
            db.add(SceneRevision(
                id=str(uuid.uuid4()),
                scene_id=scene_doc.id,
                workspace_id=workspace_id,
                version_no=scene_doc.current_version_no,
                scene_json=scene_doc.scene_json,
                content_hash=applied["scene"].get("provenance", {}).get("contentHash", str(uuid.uuid4())[:12]),
                change_summary="Copilot Visual Quality Intelligence auto-fix",
                created_by_id=user_id,
            ))
            await db.commit()
            return _response(
                intent="auto_fix_quality",
                status="executed",
                executed=True,
                studio_context=studio_context,
                capabilities_used=["brand_consistency_check", "natural_language_editing"],
                summary=f"Applied {len(applied['fixes_applied'])} fixes to '{scene_doc.title}' (v{scene_doc.current_version_no}, score {applied['after']['score']}/100).",
                result={"scene_id": scene_doc.id, "quality_gate": applied["after"], "fixes_applied": applied["fixes_applied"]},
                suggested_tab="design",
            )

        return _response(
            intent="audit_workspace",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["brand_consistency_check"],
            summary=f"QualityGate evaluated '{scene_doc.title}': score {qg['score']}/100 ({qg['blocking_count']} blocking, {qg['warning_count']} warnings). {qg['epistemic_notice']}",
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

    # 3. Natural-language scene layer editing (set headline / subtext / CTA / delete layer)
    m_edit_hl = re.search(r"(?:change|set|update|replace)\s+(?:the\s+)?(headline|subtext|kicker|cta)\s+(?:to|with|=)\s+[\"']?(.+?)[\"']?$", raw, flags=re.IGNORECASE)
    if m_edit_hl:
        field_name = m_edit_hl.group(1).lower()
        new_text = m_edit_hl.group(2).strip().strip("\"'")
        role_map = {"headline": "headline", "subtext": "subtext", "kicker": "kicker", "cta": "cta_container"}
        target_role = role_map[field_name]
        if not scene_doc:
            return _response(
                intent="nl_edit_scene",
                status="info",
                executed=False,
                studio_context=studio_context,
                summary=f"Select a scene in Design Studio first so I can update its {field_name} to '{new_text}'.",
                suggested_tab="design",
            )
        if not confirmed:
            return _response(
                intent="nl_edit_scene",
                status="confirmation_required",
                executed=False,
                requires_confirmation=True,
                studio_context=studio_context,
                capabilities_used=["natural_language_editing"],
                pending_action={"type": "nl_edit_scene", "scene_id": scene_doc.id, "role": target_role, "new_text": new_text},
                summary=f"Confirm updating {field_name} on '{scene_doc.title}' to '{new_text}' (saves a new SceneRevision)?",
                suggested_tab="design",
            )
        sg = json.loads(scene_doc.scene_json)
        edited_count = 0
        for lyr in sg.get("layers", []):
            if lyr.get("role") == target_role or (target_role == "cta_container" and lyr.get("role") == "cta_text"):
                lyr.setdefault("content", {})["text"] = new_text
                edited_count += 1
        sg["provenance"]["contentHash"] = compute_scene_hash(sg)
        qg_after = evaluate_scene_quality(sg, brand_dna_input=brand_dna)
        sg["provenance"]["qualityGateScore"] = qg_after["score"]
        scene_doc.scene_json = json.dumps(sg)
        scene_doc.current_version_no += 1
        scene_doc.quality_score = qg_after["score"]
        db.add(SceneRevision(
            id=str(uuid.uuid4()),
            scene_id=scene_doc.id,
            workspace_id=workspace_id,
            version_no=scene_doc.current_version_no,
            scene_json=scene_doc.scene_json,
            content_hash=sg["provenance"]["contentHash"],
            change_summary=f"Copilot updated {field_name} to '{new_text[:40]}'",
            created_by_id=user_id,
        ))
        await db.commit()
        return _response(
            intent="nl_edit_scene",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["natural_language_editing"],
            summary=f"Updated {field_name} on '{scene_doc.title}' ({edited_count} layer(s), now v{scene_doc.current_version_no}, QualityGate {qg_after['score']}/100).",
            result={"scene_id": scene_doc.id, "version_no": scene_doc.current_version_no, "quality_score": qg_after["score"], "edited_layers": edited_count},
            suggested_tab="design",
        )

    # 4. Adaptive format reflow / resize command
    if any(tok in low for tok in ("resize", "reflow", "9:16", "1:1", "16:9", "4:5", "thumbnail", "story", "reel", "landscape ad", "slide", "portrait", "square")):
        target_ratio, target_format = _detect_format_from_text(low)
        m_custom = re.search(r"(\d{3,4})\s*[x×]\s*(\d{3,4})", low)
        cw = int(m_custom.group(1)) if m_custom else None
        ch = int(m_custom.group(2)) if m_custom else None
        if cw and ch:
            target_ratio = "custom"
            target_format = "custom"

        if not scene_doc:
            return _response(
                intent="reflow_scene",
                status="info",
                executed=False,
                studio_context=studio_context,
                capabilities_used=["design_suggestions"],
                summary=f"Open or select a scene first to adapt cleanly to {target_format or target_ratio}.",
                suggested_tab="design",
            )
        if not confirmed:
            return _response(
                intent="reflow_scene",
                status="confirmation_required",
                executed=False,
                requires_confirmation=True,
                studio_context=studio_context,
                capabilities_used=["natural_language_editing", "design_suggestions"],
                pending_action={"type": "reflow_scene", "scene_id": scene_doc.id, "target_aspect": target_ratio, "target_format": target_format, "custom_width": cw, "custom_height": ch},
                summary=f"Confirm adapting '{scene_doc.title}' layout, hierarchy, and safe zones to {target_format or target_ratio} (saves a new SceneRevision)?",
                suggested_tab="design",
            )
        reflowed = reflow_scene_graph(
            json.loads(scene_doc.scene_json),
            target_aspect=target_ratio,
            brand_dna_input=brand_dna,
            target_format=target_format,
            custom_width=cw,
            custom_height=ch,
        )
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
                change_summary=f"Assistant adaptive reflow to {target_format or target_ratio}",
                created_by_id=user_id,
            )
        )
        await db.commit()
        return _response(
            intent="reflow_scene",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["natural_language_editing", "design_suggestions"],
            summary=f"Reflowed '{scene_doc.title}' cleanly to {target_format or target_ratio} ({reflowed['canvas']['width']}x{reflowed['canvas']['height']}, v{scene_doc.current_version_no}, QualityGate {qg_after['score']}/100).",
            result={
                "scene_id": scene_doc.id,
                "target_aspect": reflowed["canvas"]["aspectRatio"],
                "target_format": target_format,
                "version_no": scene_doc.current_version_no,
                "quality_score": qg_after["score"],
            },
            suggested_tab="design",
        )

    # 5. Creative Recommendations & Design Suggestions (grounded in Creative Genome + SceneGraph)
    if any(tok in low for tok in ("recommend", "genome", "design suggestion", "layout tip", "creative direction", "suggest")):
        kits = (await db.execute(select(BrandKit).where(BrandKit.workspace_id == workspace_id))).scalars().all()
        bvs = (await db.execute(select(BrandDNAVersion).where(BrandDNAVersion.workspace_id == workspace_id))).scalars().all()
        scns = (await db.execute(select(SceneDocument).where(SceneDocument.workspace_id == workspace_id))).scalars().all()
        revs = (await db.execute(select(ReviewRequest).where(ReviewRequest.workspace_id == workspace_id))).scalars().all()
        camps = (await db.execute(select(Campaign).where(Campaign.workspace_id == workspace_id))).scalars().all()
        delivs = (await db.execute(select(CampaignDeliverable).where(CampaignDeliverable.workspace_id == workspace_id))).scalars().all()
        genome = synthesize_creative_genome(
            workspace_id=workspace_id,
            brand_kits=[{"id": k.id, "name": k.name, "description": k.description} for k in kits],
            brand_versions=[{"id": b.id, "dna_json": b.dna_json} for b in bvs],
            scenes=[{"id": s.id, "project_id": s.project_id, "brand_version_id": s.brand_version_id, "scene_json": s.scene_json, "status": "approved" if any(r.scene_id == s.id and r.decision == "approved" for r in revs) else "draft"} for s in scns],
            copy_docs=[{"id": c.id, "project_id": c.project_id, "tone": c.tone, "cta": c.cta, "doc_type": c.doc_type, "headline": c.headline, "hooks_json": c.hooks_json, "status": c.status} for c in copy_docs],
            campaigns=[{"id": c.id, "project_id": c.project_id, "brand_version_id": c.brand_version_id, "status": c.status} for c in camps],
            deliverables=[{"id": d.id, "campaign_id": d.campaign_id, "scene_id": d.scene_id, "copy_document_id": d.copy_document_id, "channel": d.channel, "aspect_ratio": d.aspect_ratio, "headline": d.headline, "cta": d.cta, "quality_score": d.quality_score, "approval_status": d.approval_status} for d in delivs],
            reviews=[{"id": r.id, "title": r.title, "decision": r.decision, "decided_by_name": r.decided_by_name, "scene_id": r.scene_id, "campaign_id": r.campaign_id} for r in revs],
            approved_only=True,
            source_project_id=project_id,
        )
        asset_recs = [{"id": a.id, "file_name": a.file_name, "mime_type": a.mime_type} for a in assets[:5]]
        design_tips = [
            f"Adapt master design cleanly across 8 formats ({', '.join(list(ADAPTIVE_FORMAT_PROFILES.keys())[:4])}, etc.) while keeping headline contrast >= 4.5:1.",
            "Keep CTA + headline column left/center aligned within <= 16px tolerance to pass QG-07 alignment checks.",
        ]
        det_recs = [r["recommendation"] for r in genome["deterministic_recommendations"]]
        return _response(
            intent="creative_recommendations",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["creative_recommendations", "design_suggestions", "asset_recommendations"],
            summary=(
                f"Deterministic Genome ({genome['source_count']} approved records): "
                + " | ".join(det_recs)
                + f" | Available assets: {len(assets)}."
            ),
            result={"genome": genome, "asset_recommendations": asset_recs, "design_suggestions": design_tips},
            suggested_tab="brand" if not assets_count else "design",
        )

    # 6. Asset recommendations query
    if any(tok in low for tok in ("asset recommendation", "recommend asset", "which image", "find photo", "missing asset", "stock", "font recommendation")):
        imgs = [{"id": a.id, "file_name": a.file_name, "mime_type": a.mime_type, "width": a.width, "height": a.height} for a in assets if (a.mime_type or "").startswith("image/")][:6]
        auds = [{"id": a.id, "file_name": a.file_name, "mime_type": a.mime_type} for a in assets if (a.mime_type or "").startswith("audio/")][:4]
        vids = [{"id": a.id, "file_name": a.file_name, "mime_type": a.mime_type} for a in assets if (a.mime_type or "").startswith("video/")][:4]
        typo = brand_dna.deterministicRules.typography if brand_dna else None
        font_rec = f"Brand fonts: Heading '{typo.heading.family}', Body '{typo.body.family}'" if typo else "TypeVault OFL pairings: Plus Jakarta Sans + Inter"
        return _response(
            intent="asset_recommendations",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["asset_recommendations"],
            summary=f"Workspace asset match: {len(imgs)} image(s), {len(vids)} video clip(s), {len(auds)} audio track(s). {font_rec}. Use Asset Library (Openverse / Iconify / Unsplash) for licensed stock expansion.",
            result={"images": imgs, "videos": vids, "audio": auds, "typography_recommendation": font_rec},
            suggested_tab="assets",
        )

    # 7. Workflow creation from natural language
    if any(tok in low for tok in ("workflow", "automation", "pipeline")) and any(tok in low for tok in ("create", "build", "make", "generate", "design", "automate")):
        recipes = get_workflow_recipes()
        chosen = copy.deepcopy(recipes[0])
        if "conditional" in low or "score" in low or "escalat" in low:
            chosen = copy.deepcopy(recipes[1])
        elif "batch" in low or "csv" in low:
            chosen = copy.deepcopy(recipes[2])
        wf_name = f"Copilot: {raw[:48]}"
        if not confirmed:
            return _response(
                intent="create_workflow",
                status="confirmation_required",
                executed=False,
                requires_confirmation=True,
                studio_context=studio_context,
                capabilities_used=["workflow_creation"],
                pending_action={"type": "create_workflow", "name": wf_name, "recipe_id": chosen["recipe_id"], "nodes": chosen["nodes"], "edges": chosen["edges"]},
                summary=f"Confirm creating reusable {len(chosen['nodes'])}-node visual workflow '{wf_name}' (trigger: {chosen['trigger_type']})?",
                result={"nodes": chosen["nodes"], "edges": chosen["edges"]},
                suggested_tab="workflows",
            )
        wf_def = WorkflowDefinition(
            id=str(uuid.uuid4()),
            workspace_id=workspace_id,
            project_id=proj.id if proj else None,
            name=wf_name,
            description=raw,
            trigger_type=chosen["trigger_type"],
            is_template=False,
            nodes_json=json.dumps(chosen["nodes"]),
            edges_json=json.dumps(chosen["edges"]),
            created_by_id=user_id,
        )
        db.add(wf_def)
        await db.commit()
        return _response(
            intent="create_workflow",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["workflow_creation"],
            summary=f"Saved reusable {len(chosen['nodes'])}-node visual workflow '{wf_name}' in Workflow Automation.",
            result={"definition_id": wf_def.id, "name": wf_name, "nodes": chosen["nodes"], "edges": chosen["edges"]},
            suggested_tab="workflows",
        )

    # 8. Translation & multilingual localization
    if any(tok in low for tok in ("translate", "localize", "multilingual", "in spanish", "in french", "in arabic", "in urdu", "in german")):
        lang_match = re.search(r"\b(spanish|french|arabic|urdu|german|portuguese|japanese|hindi)\b", low)
        target_lang = lang_match.group(1) if lang_match else "target locale"
        source_text = (copy_docs[0].body if copy_docs else raw)
        is_rtl = target_lang in ("arabic", "urdu")
        try:
            live = await external_provider_registry.generate_live(
                prompt=f"Translate faithfully into {target_lang} preserving brand tone ({brand_dna.advisoryGuidance.voiceTone if brand_dna else 'authoritative'}):\n{source_text}",
                system_prompt="You are a concise native creative translator. Return only the translated copy.",
                provider_id=provider_id,
                workspace_id=workspace_id,
                user_id=user_id,
                messages=messages,
            )
            return _response(
                intent="translate_copy",
                status="executed",
                executed=True,
                studio_context=studio_context,
                capabilities_used=["translation"],
                summary=f"Translated to {target_lang} via {live['provider']}:{live['model']}: {live['text']}",
                result={"target_language": target_lang, "rtl": is_rtl, "translated_text": live["text"], "provider": live["provider"], "model": live["model"]},
                suggested_tab="writing",
            )
        except Exception as exc:
            return _response(
                intent="translate_copy",
                status="provider_unavailable",
                executed=False,
                studio_context=studio_context,
                capabilities_used=["translation"],
                summary=(
                    f"Translation to {target_lang} requires an active AI provider in Providers & Vault ({exc}). "
                    f"Use Batch Studio Multilingual mode with translated CSV locale rows ({'RTL alignment enabled' if is_rtl else 'LTR layout'}) when offline."
                ),
                warnings=[str(exc)],
                result={"target_language": target_lang, "rtl": is_rtl, "source_text": source_text},
                suggested_tab="batch",
            )

    # 9. Script improvement (hook tightening & CTA sharpness)
    if any(tok in low for tok in ("improve script", "sharpen script", "polish script", "improve copy", "hook")):
        src_doc = copy_docs[0] if copy_docs else None
        base_text = src_doc.body if src_doc else raw
        improved_body = (
            f"[0-3s Hook] Stop scrolling — {brand_dna.brandName if brand_dna else 'Creator Engine'} solves the bottleneck.\n"
            f"[3-12s Proof] {base_text[:180]}\n"
            f"[12-15s CTA] {src_doc.cta if (src_doc and src_doc.cta) else 'Try It Now'}"
        )
        mode_used = "deterministic_structure"
        if use_live_ai:
            try:
                live = await external_provider_registry.generate_live(
                    prompt=f"Improve pacing, 3-second hook, and CTA punchiness:\n{base_text}",
                    system_prompt="You are a senior video script doctor. Keep it tight and factual.",
                    provider_id=provider_id,
                    workspace_id=workspace_id,
                    user_id=user_id,
                    messages=messages,
                )
                improved_body = live["text"]
                mode_used = f"{live['provider']}:{live['model']}"
            except Exception:
                pass
        return _response(
            intent="improve_script",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["script_improvement"],
            summary=f"Structured 15s script upgrade ({mode_used}):\n{improved_body}",
            result={"source_copy_id": src_doc.id if src_doc else None, "improved_script": improved_body, "mode": mode_used},
            suggested_tab="writing",
        )

    # 10. Create multi-channel 11-stage Campaign Factory deliverables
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
                studio_context=studio_context,
                capabilities_used=["campaign_planning"],
                pending_action={"type": "create_campaign", "offer": offer, "channels": channels},
                summary=f"Confirm creating a persistent 11-stage Campaign with {len(channels)} BrandDNA-governed SceneGraph deliverables for '{offer}'?",
                suggested_tab="campaigns",
            )
        camp_name = f"Assistant: {offer[:48]}"
        objective = f"Drive engagement for {proj.title if proj else 'Workspace Launch'}"
        pipeline = await build_campaign_pipeline(
            campaign_name=camp_name,
            objective=objective,
            offer=offer,
            audience="Target Customers",
            channels=channels,
            brand_dna_input=brand_dna,
            available_asset_ids=[a.id for a in assets if (a.mime_type or "").startswith("image/")][:2],
        )
        delivs = pipeline["deliverables"]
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
            research_inputs_json=json.dumps(pipeline["research_inputs"]),
            content_plan_json=json.dumps(pipeline["content_plan"]),
            stage_trace_json=json.dumps(pipeline["stage_trace"]),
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
                quality_report_json=json.dumps(qg),
                selected_asset_ids_json=json.dumps(item.get("selected_asset_ids", [])),
                media_outputs_json=json.dumps(item.get("media_outputs", {})),
                approval_status="pending",
                status="ready" if qg["passed"] else "needs_review",
            )
            db.add(deliv_row)
            saved_delivs.append({"id": deliv_row.id, "channel": item["channel"], "aspect_ratio": item["aspect_ratio"], "scene_id": scn_id})
        await db.commit()
        return _response(
            intent="create_campaign",
            status="executed",
            executed=True,
            studio_context=studio_context,
            capabilities_used=["campaign_planning"],
            summary=f"Created 11-stage persisted campaign '{camp_name}' with {len(saved_delivs)} SceneGraph deliverables ({', '.join(d['aspect_ratio'] for d in saved_delivs)}).",
            result={
                "campaign_id": camp_id,
                "deliverables_count": len(saved_delivs),
                "deliverables": saved_delivs,
                "stage_trace": pipeline["stage_trace"],
                "scene_id": saved_delivs[0]["scene_id"] if saved_delivs else None,
            },
            suggested_tab="campaigns",
        )

    # 11. Content generation -> persist CopyDocument (with optional live AI routing)
    doc_type = "social_caption"
    if "blog" in low or "article" in low:
        doc_type = "blog_post"
    elif "script" in low or "video" in low:
        doc_type = "script"
    elif "email" in low:
        doc_type = "email"

    gen_mode = (provider_id or "auto") if use_live_ai else "deterministic"
    copy_res = await generate_structured_copy(
        topic=raw[:140],
        objective=f"Support {proj.title if proj else 'Brand Launch'}",
        doc_type=doc_type,
        brand_name=brand_dna.brandName if brand_dna else "Creator Brand",
        mode=gen_mode,
        allow_deterministic_fallback=True,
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
        studio_context=studio_context,
        capabilities_used=["content_generation"],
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
