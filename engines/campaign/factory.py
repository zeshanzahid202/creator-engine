"""
Creator Engine — Integrated Clean-Room Campaign Factory (`engines.campaign.factory`)
Transforms a structured campaign brief + BrandDNA v1.0 into multi-channel
reflowed SceneGraph v1.0 compositions, copy drafts, and QualityGate scores.
"""

from __future__ import annotations

import copy
import uuid
from typing import Any, Dict, List, Optional

from engines.intelligence.provider_registry import generate_structured_copy
from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import compute_scene_hash, get_scene_templates, reflow_scene_graph
from engines.reflow.scene_graph import validate_scene_graph

CHANNEL_DEFAULTS: Dict[str, Dict[str, str]] = {
    "instagram_feed": {"aspectRatio": "1:1", "safeZone": "square_clean", "docType": "social_caption"},
    "instagram_story": {"aspectRatio": "9:16", "safeZone": "ig_story", "docType": "ad_copy"},
    "tiktok": {"aspectRatio": "9:16", "safeZone": "tiktok_reels", "docType": "script"},
    "youtube_shorts": {"aspectRatio": "9:16", "safeZone": "yt_shorts", "docType": "script"},
    "linkedin": {"aspectRatio": "16:9", "safeZone": "landscape_web", "docType": "ad_copy"},
    "facebook_feed": {"aspectRatio": "4:5", "safeZone": "ig_story", "docType": "social_caption"},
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
    """Build deterministic multi-channel deliverables backed by SceneGraph v1.0 & QualityGate v1.0."""
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    brand_name = brand_dna.brandName if brand_dna else "Creator Brand"
    brand_version_id = brand_dna.brandVersionId if brand_dna else "bv_default"
    tone = brand_dna.advisoryGuidance.voiceTone if brand_dna else "authoritative"
    logo_asset_id = brand_dna.deterministicRules.logoGovernance.logoAssetId if brand_dna else None

    templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
    base_template = templates.get(template_id, templates["tpl_product_launch"])

    results: List[Dict[str, Any]] = []
    target_channels = channels or ["instagram_feed", "tiktok", "linkedin"]

    for ch in target_channels:
        cfg = CHANNEL_DEFAULTS.get(ch, {"aspectRatio": "1:1", "safeZone": "square_clean", "docType": "social_caption"})
        copy_res = await generate_structured_copy(
            topic=offer,
            objective=objective,
            doc_type=cfg["docType"],
            brand_name=brand_name,
            tone=tone,
            cta=cta,
            language=language,
            mode=generation_mode,
        )

        # Customize base SceneGraph cleanly with campaign offer, audience, CTA, and assets
        scene_dict = copy.deepcopy(base_template)
        scene_dict["id"] = f"scn_{uuid.uuid4().hex[:10]}"
        scene_dict["brandVersionId"] = brand_version_id

        for layer in scene_dict["layers"]:
            role = layer["role"]
            content = layer.setdefault("content", {})
            if role == "kicker":
                content["text"] = f"{brand_name.upper()} · {audience.upper()[:24]}"
            elif role == "headline":
                content["text"] = offer[:110]
            elif role == "subtext":
                content["text"] = f"{campaign_name}: {objective}"[:140]
            elif role == "cta_container":
                content["text"] = cta[:24]
            elif role == "brand_logo" and logo_asset_id and not hero_asset_id:
                content["assetId"] = None
            elif role == "hero_media" and hero_asset_id:
                content["assetId"] = hero_asset_id
            elif role == "disclaimer" and brand_dna and brand_dna.deterministicRules.lexicalRules.requiredDisclaimers:
                content["text"] = brand_dna.deterministicRules.lexicalRules.requiredDisclaimers[0]

        reflowed_scene = reflow_scene_graph(
            scene_dict,
            target_aspect=cfg["aspectRatio"],
            target_safe_zone=cfg["safeZone"],
            brand_dna_input=brand_dna,
        )
        qg = evaluate_scene_quality(
            reflowed_scene,
            brand_dna_input=brand_dna,
            extra_text_checks=[copy_res["body"], *copy_res["hooks"]],
        )
        reflowed_scene["provenance"]["qualityGateScore"] = qg["score"]
        reflowed_scene["provenance"]["contentHash"] = compute_scene_hash(reflowed_scene)
        validate_scene_graph(reflowed_scene)

        results.append(
            {
                "channel": ch,
                "aspect_ratio": cfg["aspectRatio"],
                "safe_zone_preset": cfg["safeZone"],
                "headline": offer[:110],
                "caption": copy_res["body"],
                "cta": cta,
                "copy_payload": copy_res,
                "scene_graph": reflowed_scene,
                "quality_gate": qg,
            }
        )

    return results
