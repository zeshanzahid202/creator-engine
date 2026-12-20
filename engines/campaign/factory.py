"""
Creator Engine — Integrated Clean-Room Campaign Factory (`engines.campaign.factory`)
Transforms a structured campaign brief + research inputs + BrandDNA v1.0 + optional
Creative Genome into coordinated multi-channel deliverables across the 11-stage pipeline:
Brief -> Research Inputs -> BrandDNA -> Content Plan -> Writing -> Design ->
Asset Selection -> Media Production -> QualityGate -> Approval -> Export.

Also supports editing and regenerating individual deliverables without rebuilding sibling items.
"""

from __future__ import annotations

import copy
import time
import uuid
from typing import Any, Dict, List, Optional

from engines.intelligence.provider_registry import generate_structured_copy
from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import compute_scene_hash, get_scene_templates, reflow_scene_graph
from engines.reflow.scene_graph import validate_scene_graph

CHANNEL_DEFAULTS: Dict[str, Dict[str, str]] = {
    "instagram_feed": {"aspectRatio": "1:1", "safeZone": "square_clean", "docType": "social_caption", "format": "square_post"},
    "instagram_story": {"aspectRatio": "9:16", "safeZone": "ig_story", "docType": "ad_copy", "format": "story"},
    "tiktok": {"aspectRatio": "9:16", "safeZone": "tiktok_reels", "docType": "script", "format": "reel"},
    "youtube_shorts": {"aspectRatio": "9:16", "safeZone": "yt_shorts", "docType": "script", "format": "reel"},
    "youtube_thumbnail": {"aspectRatio": "16:9", "safeZone": "yt_thumbnail", "docType": "ad_copy", "format": "youtube_thumbnail"},
    "linkedin": {"aspectRatio": "16:9", "safeZone": "landscape_web", "docType": "ad_copy", "format": "presentation_slide"},
    "facebook_feed": {"aspectRatio": "4:5", "safeZone": "portrait_feed", "docType": "social_caption", "format": "portrait_post"},
    "ad_landscape": {"aspectRatio": "1.91:1", "safeZone": "landscape_web", "docType": "ad_copy", "format": "landscape_ad"},
}


def synthesize_research_inputs(
    *,
    campaign_name: str,
    objective: str,
    offer: str,
    audience: str,
    explicit_research: Optional[Dict[str, Any]] = None,
    genome_profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build structured deterministic research inputs grounded in brief & optional Creative Genome."""
    exp = dict(explicit_research or {})
    g_writing = (genome_profile or {}).get("writing_style") or {}
    g_layout = (genome_profile or {}).get("layout_patterns") or {}

    keywords = list(exp.get("keywords") or [w.strip(",.") for w in offer.split() if len(w.strip(",.")) >= 4][:5])
    pain_points = list(
        exp.get("pain_points")
        or [
            f"Slow cross-channel creative turnaround for {audience}",
            f"Maintaining brand consistency across multi-format {campaign_name} drops",
        ]
    )
    proof_points = list(
        exp.get("proof_points")
        or [
            f"Offer proposition: {offer[:110]}",
            f"Measurable QualityGate compliance against brand tokens",
        ]
    )
    return {
        "audience_segment": audience,
        "primary_objective": objective,
        "keywords": keywords,
        "pain_points": pain_points,
        "proof_points": proof_points,
        "genome_signals_used": bool(genome_profile and (genome_profile.get("source_count") or 0) > 0),
        "preferred_tone": g_writing.get("dominant_tone") or exp.get("tone"),
        "preferred_aspect": g_layout.get("preferred_aspect_ratio"),
    }


async def _build_single_deliverable_payload(
    *,
    channel: str,
    campaign_name: str,
    objective: str,
    offer: str,
    audience: str,
    brand_dna: Optional[BrandDNAV1],
    template_id: str,
    cta: str,
    language: str,
    generation_mode: str,
    hero_asset_id: Optional[str],
    angle_note: str = "",
    custom_headline: Optional[str] = None,
    custom_caption: Optional[str] = None,
    override_aspect_ratio: Optional[str] = None,
) -> Dict[str, Any]:
    brand_name = brand_dna.brandName if brand_dna else "Creator Brand"
    brand_version_id = brand_dna.brandVersionId if brand_dna else "bv_default"
    tone = brand_dna.advisoryGuidance.voiceTone if brand_dna else "authoritative"
    logo_asset_id = brand_dna.deterministicRules.logoGovernance.logoAssetId if brand_dna else None

    templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
    base_template = templates.get(template_id, templates["tpl_product_launch"])

    cfg = CHANNEL_DEFAULTS.get(
        channel,
        {"aspectRatio": "1:1", "safeZone": "square_clean", "docType": "social_caption", "format": "square_post"},
    )
    target_ar = override_aspect_ratio or cfg["aspectRatio"]

    copy_res = await generate_structured_copy(
        topic=f"{offer} ({angle_note})" if angle_note else offer,
        objective=objective,
        doc_type=cfg["docType"],
        brand_name=brand_name,
        tone=tone,
        cta=cta,
        language=language,
        mode=generation_mode,
    )
    final_headline = (custom_headline or offer)[:110]
    final_caption = custom_caption or copy_res["body"]

    scene_dict = copy.deepcopy(base_template)
    scene_dict["id"] = f"scn_{uuid.uuid4().hex[:10]}"
    scene_dict["brandVersionId"] = brand_version_id

    has_hero_layer = False
    selected_assets: List[str] = []
    if logo_asset_id:
        selected_assets.append(logo_asset_id)
    if hero_asset_id:
        selected_assets.append(hero_asset_id)

    for layer in scene_dict["layers"]:
        role = layer["role"]
        content = layer.setdefault("content", {})
        if role == "kicker":
            content["text"] = f"{brand_name.upper()} · {audience.upper()[:24]}"
        elif role == "headline":
            content["text"] = final_headline
        elif role == "subtext":
            content["text"] = f"{campaign_name}: {objective}"[:140]
        elif role == "cta_container":
            content["text"] = cta[:24]
        elif role == "brand_logo" and logo_asset_id:
            content["assetId"] = logo_asset_id
        elif role == "hero_media" and hero_asset_id:
            content["assetId"] = hero_asset_id
            has_hero_layer = True
        elif role == "disclaimer" and brand_dna and brand_dna.deterministicRules.lexicalRules.requiredDisclaimers:
            content["text"] = brand_dna.deterministicRules.lexicalRules.requiredDisclaimers[0]

    if hero_asset_id and not has_hero_layer:
        cw = int(scene_dict.get("canvas", {}).get("width") or 1080)
        ch_px = int(scene_dict.get("canvas", {}).get("height") or 1080)
        scene_dict["layers"].append({
            "id": f"lyr_hero_{uuid.uuid4().hex[:6]}",
            "type": "image",
            "role": "hero_media",
            "name": "Hero Artwork",
            "visible": True,
            "locked": False,
            "geometry": {
                "x": round(cw * 0.62, 1),
                "y": round(ch_px * 0.14, 1),
                "width": round(cw * 0.30, 1),
                "height": round(cw * 0.30, 1),
                "rotation": 0,
                "opacity": 0.96,
                "zIndex": 2,
            },
            "content": {"assetId": hero_asset_id, "fit": "cover"},
            "style": {"fill": "$dna.color.surface", "cornerRadius": 18, "blendMode": "normal"},
        })

    reflowed_scene = reflow_scene_graph(
        scene_dict,
        target_aspect=target_ar,
        target_safe_zone=cfg["safeZone"] if not override_aspect_ratio else None,
        brand_dna_input=brand_dna,
        target_format=cfg.get("format") if not override_aspect_ratio else None,
    )
    qg = evaluate_scene_quality(
        reflowed_scene,
        brand_dna_input=brand_dna,
        extra_text_checks=[final_caption, *copy_res.get("hooks", [])],
    )
    reflowed_scene["provenance"]["qualityGateScore"] = qg["score"]
    reflowed_scene["provenance"]["contentHash"] = compute_scene_hash(reflowed_scene)
    validate_scene_graph(reflowed_scene)

    media_plan = {
        "visual_dimensions": f"{reflowed_scene['canvas']['width']}x{reflowed_scene['canvas']['height']}",
        "audio_cue": f"Voiceover script ready ({len(final_caption.split())} words)" if cfg["docType"] == "script" else None,
        "motion_ready": True,
    }

    return {
        "channel": channel,
        "aspect_ratio": reflowed_scene["canvas"]["aspectRatio"],
        "safe_zone_preset": reflowed_scene["canvas"]["safeZonePreset"],
        "format_profile": cfg.get("format"),
        "headline": final_headline,
        "caption": final_caption,
        "cta": cta,
        "copy_payload": {**copy_res, "body": final_caption},
        "scene_graph": reflowed_scene,
        "quality_gate": qg,
        "selected_asset_ids": selected_assets,
        "media_outputs": media_plan,
        "approval_status": "pending",
    }


async def build_campaign_deliverables(
    campaign_name: str,
    objective: str,
    offer: str,
    audience: str,
    channels: List[str],
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    template_id: str = "tpl_product_launch",
    cta: str = "Explore Now",
    language: str = "en",
    generation_mode: str = "deterministic",
    hero_asset_id: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Backwards-compatible entrypoint returning deliverables list."""
    pipeline = await build_campaign_pipeline(
        campaign_name=campaign_name,
        objective=objective,
        offer=offer,
        audience=audience,
        channels=channels,
        brand_dna_input=brand_dna_input,
        template_id=template_id,
        cta=cta,
        language=language,
        generation_mode=generation_mode,
        hero_asset_id=hero_asset_id,
    )
    return pipeline["deliverables"]


async def build_campaign_pipeline(
    *,
    campaign_name: str,
    objective: str,
    offer: str,
    audience: str,
    channels: List[str],
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    template_id: str = "tpl_product_launch",
    cta: str = "Explore Now",
    language: str = "en",
    generation_mode: str = "deterministic",
    hero_asset_id: Optional[str] = None,
    available_asset_ids: Optional[List[str]] = None,
    research_inputs: Optional[Dict[str, Any]] = None,
    genome_profile: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Execute the complete 11-stage Campaign Factory pipeline:
    1. Brief -> 2. Research -> 3. BrandDNA -> 4. Content Plan -> 5. Writing ->
    6. Design -> 7. Asset Selection -> 8. Media Production -> 9. QualityGate ->
    10. Approval -> 11. Export-ready Package.
    """
    t_start = time.perf_counter()
    target_channels = channels or ["instagram_feed", "tiktok", "linkedin"]
    stage_trace: List[Dict[str, Any]] = []

    def _trace(stage: str, title: str, detail: str, status: str = "completed") -> None:
        stage_trace.append({
            "stage": stage,
            "title": title,
            "status": status,
            "detail": detail,
        })

    # Stage 1: Brief
    _trace("brief", "Structured Brief", f"Campaign '{campaign_name}' targeting {audience} across {len(target_channels)} channel(s).")

    # Stage 2: Research Inputs
    research = synthesize_research_inputs(
        campaign_name=campaign_name,
        objective=objective,
        offer=offer,
        audience=audience,
        explicit_research=research_inputs,
        genome_profile=genome_profile,
    )
    _trace("research_inputs", "Research Inputs", f"Extracted {len(research['keywords'])} keywords and {len(research['pain_points'])} audience pain points.")

    # Stage 3: BrandDNA
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    _trace(
        "brand_dna",
        "BrandDNA Resolution",
        f"Bound BrandDNA '{brand_dna.brandName}'" if brand_dna else "Workspace default visual tokens applied.",
    )

    # Stage 4: Content Plan
    content_plan: List[Dict[str, Any]] = []
    for idx, ch in enumerate(target_channels):
        cfg = CHANNEL_DEFAULTS.get(ch, {"aspectRatio": "1:1", "safeZone": "square_clean", "docType": "social_caption", "format": "square_post"})
        content_plan.append({
            "channel": ch,
            "doc_type": cfg["docType"],
            "aspect_ratio": cfg["aspectRatio"],
            "safe_zone": cfg["safeZone"],
            "angle": research["proof_points"][idx % len(research["proof_points"])],
        })
    _trace("content_plan", "Multi-Channel Content Plan", f"Planned {len(content_plan)} coordinated channel briefs.")

    # Stage 7 pre-selection: Hero asset auto-selection from workspace pool if none specified
    chosen_hero = hero_asset_id or (available_asset_ids[0] if available_asset_ids else None)

    deliverables: List[Dict[str, Any]] = []
    for idx, plan_item in enumerate(content_plan):
        row = await _build_single_deliverable_payload(
            channel=plan_item["channel"],
            campaign_name=campaign_name,
            objective=objective,
            offer=offer,
            audience=audience,
            brand_dna=brand_dna,
            template_id=template_id,
            cta=cta,
            language=language,
            generation_mode=generation_mode,
            hero_asset_id=chosen_hero,
            angle_note=plan_item["angle"],
        )
        deliverables.append(row)

    _trace("writing", "Writing Stage", f"Generated {len(deliverables)} copy drafts ({generation_mode}).")
    _trace("design", "Design Composition & Adaptive Reflow", f"Composed {len(deliverables)} editable SceneGraph v1.0 documents.")
    _trace("asset_selection", "Asset Selection", f"Bound hero_asset={chosen_hero or 'none'} and brand logo governance.")
    _trace("media_production", "Media & Motion Cue Preparation", "Prepared channel dimensions, storyboard & audio cue specs.")
    avg_qg = round(sum(d["quality_gate"]["score"] for d in deliverables) / max(1, len(deliverables)), 1)
    blocking_total = sum(d["quality_gate"]["blocking_count"] for d in deliverables)
    _trace("quality_gate", "Visual Quality Intelligence", f"Average score {avg_qg}/100 ({blocking_total} blocking issues).")
    _trace("approval", "Deliverable Approval Queue", "Deliverables staged for individual or batch approval.", status="pending_approval")
    _trace("export", "Campaign Export Readiness", "Ready for per-deliverable SVG/PNG/PDF or ZIP campaign package export.")

    return {
        "campaign_name": campaign_name,
        "research_inputs": research,
        "content_plan": content_plan,
        "stage_trace": stage_trace,
        "deliverables": deliverables,
        "duration_ms": round((time.perf_counter() - t_start) * 1000, 1),
    }


async def regenerate_single_deliverable(
    *,
    channel: str,
    campaign_name: str,
    objective: str,
    offer: str,
    audience: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    template_id: str = "tpl_product_launch",
    cta: str = "Explore Now",
    language: str = "en",
    generation_mode: str = "deterministic",
    hero_asset_id: Optional[str] = None,
    custom_headline: Optional[str] = None,
    custom_caption: Optional[str] = None,
    override_aspect_ratio: Optional[str] = None,
) -> Dict[str, Any]:
    """Regenerate or edit ONE deliverable cleanly without touching sibling campaign deliverables."""
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    return await _build_single_deliverable_payload(
        channel=channel,
        campaign_name=campaign_name,
        objective=objective,
        offer=offer,
        audience=audience,
        brand_dna=brand_dna,
        template_id=template_id,
        cta=cta,
        language=language,
        generation_mode=generation_mode,
        hero_asset_id=hero_asset_id,
        custom_headline=custom_headline,
        custom_caption=custom_caption,
        override_aspect_ratio=override_aspect_ratio,
    )
