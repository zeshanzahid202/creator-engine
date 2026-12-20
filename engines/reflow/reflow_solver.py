"""
Creator Engine — Deterministic 5-Stage Cross-Format Layout Reflow Solver & Template Catalog.
Zero external paid API dependencies; runs in pure Python/math and updates SceneGraph v1.0 cleanly.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
from typing import Any, Dict, List, Optional, Tuple

from engines.quality.brand_dna import BrandDNAV1, contrast_ratio, validate_brand_dna
from engines.reflow.scene_graph import SceneGraphV1, validate_scene_graph
from engines.shared_contracts import (
    ADAPTIVE_FORMAT_PROFILES,
    PLATFORM_SAFE_ZONES,
    PRESET_DIMENSIONS,
)


def compute_scene_hash(scene_dict: Dict[str, Any]) -> str:
    """Compute a deterministic SHA-256 fingerprint for scene state versioning."""
    clone = copy.deepcopy(scene_dict)
    prov = clone.get("provenance")
    if isinstance(prov, dict):
        prov = {k: v for k, v in prov.items() if k != "contentHash"}
        clone["provenance"] = prov
    canonical = json.dumps(clone, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def get_scene_templates() -> List[Dict[str, Any]]:
    """Return reusable clean-room SceneGraph v1.0 starter templates bound to $dna tokens."""
    templates: List[Dict[str, Any]] = [
        {
            "templateId": "tpl_product_launch",
            "name": "Product Launch Announcement",
            "category": "campaign_hero",
            "description": "High-contrast brand launch card with kicker, headline, subtext, CTA, and logo slot.",
            "scene": {
                "schemaVersion": "1.0.0",
                "id": "scn_tpl_launch",
                "kind": "graphic",
                "brandVersionId": "bv_default",
                "canvas": {
                    "width": 1080,
                    "height": 1080,
                    "aspectRatio": "1:1",
                    "fps": 30,
                    "durationMs": 0,
                    "background": {"type": "solid", "value": "$dna.color.background"},
                    "safeZonePreset": "square_clean",
                },
                "layers": [
                    {
                        "id": "lyr_logo",
                        "type": "logo_slot",
                        "role": "brand_logo",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 64, "width": 160, "height": 56, "rotation": 0, "opacity": 1.0, "zIndex": 1},
                        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.surface"},
                        "content": {"text": "BRAND", "assetId": None},
                    },
                    {
                        "id": "lyr_kicker",
                        "type": "text",
                        "role": "kicker",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 64, "y": 180, "width": 480, "height": 44, "rotation": 0, "opacity": 1.0, "zIndex": 2},
                        "constraints": {"minFontSize": 18, "maxFontSize": 28, "maxLines": 1, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.accent", "fontFamily": "$dna.font.caption", "fontSize": 22, "fontWeight": "700", "lineHeight": 1.2, "align": "left"},
                        "content": {"text": "NEW RELEASE"},
                    },
                    {
                        "id": "lyr_headline",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 248, "width": 952, "height": 220, "rotation": 0, "opacity": 1.0, "zIndex": 3},
                        "constraints": {"minFontSize": 32, "maxFontSize": 84, "maxLines": 3, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.heading", "fontSize": 64, "fontWeight": "800", "lineHeight": 1.15, "align": "left"},
                        "content": {"text": "Ship Every Campaign Format In Minutes"},
                    },
                    {
                        "id": "lyr_subtext",
                        "type": "text",
                        "role": "subtext",
                        "priority": 3,
                        "visible": True,
                        "geometry": {"x": 64, "y": 500, "width": 880, "height": 120, "rotation": 0, "opacity": 0.92, "zIndex": 4},
                        "constraints": {"minFontSize": 18, "maxFontSize": 34, "maxLines": 3, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.body", "fontSize": 28, "fontWeight": "400", "lineHeight": 1.35, "align": "left"},
                        "content": {"text": "Deterministic layout reflow governed strictly by your Brand DNA."},
                    },
                    {
                        "id": "lyr_cta_bg",
                        "type": "rect",
                        "role": "cta_container",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 64, "y": 700, "width": 320, "height": 72, "rotation": 0, "opacity": 1.0, "zIndex": 5},
                        "constraints": {"lockBrandToken": True},
                        "style": {"fill": "$dna.color.primary"},
                        "content": {"text": "Get Started"},
                    },
                    {
                        "id": "lyr_disclaimer",
                        "type": "text",
                        "role": "disclaimer",
                        "priority": 5,
                        "visible": True,
                        "geometry": {"x": 64, "y": 960, "width": 952, "height": 40, "rotation": 0, "opacity": 0.75, "zIndex": 6},
                        "constraints": {"minFontSize": 14, "maxFontSize": 20, "maxLines": 2, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.caption", "fontSize": 16, "fontWeight": "500", "lineHeight": 1.25, "align": "left"},
                        "content": {"text": "Terms apply. Brand-checked creative output."},
                    },
                ],
                "provenance": {"sourceTemplateId": "tpl_product_launch", "contentHash": "placeholder_0001"},
            },
        },
        {
            "templateId": "tpl_social_promo",
            "name": "Hero Visual Split Card",
            "category": "social_paid",
            "description": "Balanced split composition combining a hero visual media frame with brand copy.",
            "scene": {
                "schemaVersion": "1.0.0",
                "id": "scn_tpl_split",
                "kind": "graphic",
                "brandVersionId": "bv_default",
                "canvas": {
                    "width": 1080,
                    "height": 1080,
                    "aspectRatio": "1:1",
                    "fps": 30,
                    "durationMs": 0,
                    "background": {"type": "solid", "value": "$dna.color.surface"},
                    "safeZonePreset": "square_clean",
                },
                "layers": [
                    {
                        "id": "lyr_hero_media",
                        "type": "image",
                        "role": "hero_media",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 64, "width": 952, "height": 440, "rotation": 0, "opacity": 1.0, "zIndex": 1},
                        "constraints": {"preserveAspect": True, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.secondary"},
                        "content": {"assetId": None, "text": "Hero Media Frame"},
                    },
                    {
                        "id": "lyr_headline",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 548, "width": 952, "height": 180, "rotation": 0, "opacity": 1.0, "zIndex": 2},
                        "constraints": {"minFontSize": 28, "maxFontSize": 72, "maxLines": 3, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.heading", "fontSize": 56, "fontWeight": "800", "lineHeight": 1.18, "align": "left"},
                        "content": {"text": "Built For Consistent Multi-Channel Scale"},
                    },
                    {
                        "id": "lyr_cta_bg",
                        "type": "rect",
                        "role": "cta_container",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 64, "y": 780, "width": 300, "height": 68, "rotation": 0, "opacity": 1.0, "zIndex": 3},
                        "constraints": {"lockBrandToken": True},
                        "style": {"fill": "$dna.color.primary"},
                        "content": {"text": "Learn More"},
                    },
                ],
                "provenance": {"sourceTemplateId": "tpl_social_promo", "contentHash": "placeholder_0002"},
            },
        },
        {
            "templateId": "tpl_story_spotlight",
            "name": "Vertical Story Spotlight (9:16)",
            "category": "short_video_story",
            "description": "Mobile-first vertical layout respecting TikTok/Reels and IG Story safe zones.",
            "scene": {
                "schemaVersion": "1.0.0",
                "id": "scn_tpl_story",
                "kind": "graphic",
                "brandVersionId": "bv_default",
                "canvas": {
                    "width": 1080,
                    "height": 1920,
                    "aspectRatio": "9:16",
                    "fps": 30,
                    "durationMs": 0,
                    "background": {"type": "solid", "value": "$dna.color.background"},
                    "safeZonePreset": "tiktok_reels",
                },
                "layers": [
                    {
                        "id": "lyr_logo",
                        "type": "logo_slot",
                        "role": "brand_logo",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 170, "width": 160, "height": 56, "rotation": 0, "opacity": 1.0, "zIndex": 1},
                        "constraints": {"preserveAspect": True, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.surface"},
                        "content": {"text": "BRAND", "assetId": None},
                    },
                    {
                        "id": "lyr_hero_media",
                        "type": "image",
                        "role": "hero_media",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 260, "width": 876, "height": 540, "rotation": 0, "opacity": 1.0, "zIndex": 2},
                        "constraints": {"preserveAspect": True, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.secondary"},
                        "content": {"assetId": None, "text": "Featured Visual"},
                    },
                    {
                        "id": "lyr_headline",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 840, "width": 876, "height": 260, "rotation": 0, "opacity": 1.0, "zIndex": 3},
                        "constraints": {"minFontSize": 32, "maxFontSize": 80, "maxLines": 3, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.heading", "fontSize": 64, "fontWeight": "800", "lineHeight": 1.15, "align": "left"},
                        "content": {"text": "Automate Vertical Story Delivery"},
                    },
                    {
                        "id": "lyr_cta_bg",
                        "type": "rect",
                        "role": "cta_container",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 64, "y": 1150, "width": 320, "height": 74, "rotation": 0, "opacity": 1.0, "zIndex": 4},
                        "constraints": {"lockBrandToken": True},
                        "style": {"fill": "$dna.color.primary"},
                        "content": {"text": "Watch Now"},
                    },
                ],
                "provenance": {"sourceTemplateId": "tpl_story_spotlight", "contentHash": "placeholder_0003"},
            },
        },
        {
            "templateId": "tpl_saas_feature",
            "name": "B2B Feature & Metric Card (1:1)",
            "category": "product_marketing",
            "description": "Structured B2B capability spotlight with kicker badge, metric headline, supporting copy, and primary CTA.",
            "scene": {
                "schemaVersion": "1.0.0",
                "id": "scn_tpl_saas_feature",
                "kind": "graphic",
                "brandVersionId": "bv_default",
                "canvas": {
                    "width": 1080,
                    "height": 1080,
                    "aspectRatio": "1:1",
                    "fps": 30,
                    "durationMs": 0,
                    "background": {"type": "solid", "value": "$dna.color.background"},
                    "safeZonePreset": "square_clean",
                },
                "layers": [
                    {
                        "id": "lyr_accent_bar",
                        "type": "rect",
                        "role": "decorative",
                        "priority": 4,
                        "visible": True,
                        "geometry": {"x": 64, "y": 64, "width": 120, "height": 10, "rotation": 0, "opacity": 1.0, "zIndex": 1},
                        "constraints": {"lockBrandToken": True},
                        "style": {"fill": "$dna.color.accent"},
                        "content": {"text": ""},
                    },
                    {
                        "id": "lyr_kicker",
                        "type": "text",
                        "role": "kicker",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 64, "y": 110, "width": 720, "height": 44, "rotation": 0, "opacity": 1.0, "zIndex": 2},
                        "constraints": {"minFontSize": 18, "maxFontSize": 28, "maxLines": 1, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.accent", "fontFamily": "$dna.font.caption", "fontSize": 22, "fontWeight": "700", "lineHeight": 1.2, "align": "left"},
                        "content": {"text": "ENTERPRISE WORKFLOW"},
                    },
                    {
                        "id": "lyr_headline",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 64, "y": 184, "width": 952, "height": 240, "rotation": 0, "opacity": 1.0, "zIndex": 3},
                        "constraints": {"minFontSize": 32, "maxFontSize": 84, "maxLines": 3, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.heading", "fontSize": 66, "fontWeight": "800", "lineHeight": 1.12, "align": "left"},
                        "content": {"text": "Zero-Drift Brand Automation At Scale"},
                    },
                    {
                        "id": "lyr_subtext",
                        "type": "text",
                        "role": "subtext",
                        "priority": 3,
                        "visible": True,
                        "geometry": {"x": 64, "y": 468, "width": 900, "height": 140, "rotation": 0, "opacity": 0.9, "zIndex": 4},
                        "constraints": {"minFontSize": 18, "maxFontSize": 32, "maxLines": 3, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.body", "fontSize": 28, "fontWeight": "400", "lineHeight": 1.38, "align": "left"},
                        "content": {"text": "Unified SceneGraph v1.0, WCAG checks, and multi-channel ZIP export."},
                    },
                    {
                        "id": "lyr_cta_bg",
                        "type": "rect",
                        "role": "cta_container",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 64, "y": 760, "width": 340, "height": 74, "rotation": 0, "opacity": 1.0, "zIndex": 5},
                        "constraints": {"lockBrandToken": True},
                        "style": {"fill": "$dna.color.primary"},
                        "content": {"text": "Explore Platform"},
                    },
                ],
                "provenance": {"sourceTemplateId": "tpl_saas_feature", "contentHash": "placeholder_0004"},
            },
        },
        {
            "templateId": "tpl_youtube_thumb",
            "name": "Widescreen Video Thumbnail (16:9)",
            "category": "video_cover",
            "description": "High-contrast widescreen 16:9 thumbnail cover with split hero media slot and bold 3-word hook.",
            "scene": {
                "schemaVersion": "1.0.0",
                "id": "scn_tpl_yt_thumb",
                "kind": "graphic",
                "brandVersionId": "bv_default",
                "canvas": {
                    "width": 1920,
                    "height": 1080,
                    "aspectRatio": "16:9",
                    "fps": 30,
                    "durationMs": 0,
                    "background": {"type": "solid", "value": "$dna.color.background"},
                    "safeZonePreset": "square_clean",
                },
                "layers": [
                    {
                        "id": "lyr_hero_media",
                        "type": "image",
                        "role": "hero_media",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 1020, "y": 80, "width": 820, "height": 920, "rotation": 0, "opacity": 1.0, "zIndex": 1},
                        "constraints": {"preserveAspect": True, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.secondary"},
                        "content": {"assetId": None, "text": "Focal Visual"},
                    },
                    {
                        "id": "lyr_kicker",
                        "type": "text",
                        "role": "kicker",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 96, "y": 140, "width": 820, "height": 54, "rotation": 0, "opacity": 1.0, "zIndex": 2},
                        "constraints": {"minFontSize": 22, "maxFontSize": 36, "maxLines": 1, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.accent", "fontFamily": "$dna.font.caption", "fontSize": 30, "fontWeight": "800", "lineHeight": 1.2, "align": "left"},
                        "content": {"text": "DEEP DIVE WALKTHROUGH"},
                    },
                    {
                        "id": "lyr_headline",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 96, "y": 230, "width": 860, "height": 420, "rotation": 0, "opacity": 1.0, "zIndex": 3},
                        "constraints": {"minFontSize": 48, "maxFontSize": 120, "maxLines": 3, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.heading", "fontSize": 96, "fontWeight": "900", "lineHeight": 1.06, "align": "left"},
                        "content": {"text": "Build 10x Faster Today"},
                    },
                    {
                        "id": "lyr_cta_bg",
                        "type": "rect",
                        "role": "cta_container",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 96, "y": 760, "width": 360, "height": 84, "rotation": 0, "opacity": 1.0, "zIndex": 4},
                        "constraints": {"lockBrandToken": True},
                        "style": {"fill": "$dna.color.primary"},
                        "content": {"text": "WATCH FULL DEMO"},
                    },
                ],
                "provenance": {"sourceTemplateId": "tpl_youtube_thumb", "contentHash": "placeholder_0005"},
            },
        },
        {
            "templateId": "tpl_editorial_quote",
            "name": "Editorial Quote Portrait (4:5)",
            "category": "thought_leadership",
            "description": "Clean portrait quote frame tailored for LinkedIn carousels and Instagram editorial feeds.",
            "scene": {
                "schemaVersion": "1.0.0",
                "id": "scn_tpl_quote",
                "kind": "graphic",
                "brandVersionId": "bv_default",
                "canvas": {
                    "width": 1080,
                    "height": 1350,
                    "aspectRatio": "4:5",
                    "fps": 30,
                    "durationMs": 0,
                    "background": {"type": "solid", "value": "$dna.color.surface"},
                    "safeZonePreset": "square_clean",
                },
                "layers": [
                    {
                        "id": "lyr_logo",
                        "type": "logo_slot",
                        "role": "brand_logo",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 72, "y": 72, "width": 160, "height": 54, "rotation": 0, "opacity": 1.0, "zIndex": 1},
                        "constraints": {"preserveAspect": True, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.background"},
                        "content": {"text": "BRAND", "assetId": None},
                    },
                    {
                        "id": "lyr_kicker",
                        "type": "text",
                        "role": "kicker",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 72, "y": 240, "width": 320, "height": 48, "rotation": 0, "opacity": 1.0, "zIndex": 2},
                        "constraints": {"minFontSize": 20, "maxFontSize": 32, "maxLines": 1, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.accent", "fontFamily": "$dna.font.caption", "fontSize": 24, "fontWeight": "700", "lineHeight": 1.2, "align": "left"},
                        "content": {"text": "CREATIVE PRINCIPLES"},
                    },
                    {
                        "id": "lyr_headline",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 72, "y": 320, "width": 936, "height": 440, "rotation": 0, "opacity": 1.0, "zIndex": 3},
                        "constraints": {"minFontSize": 32, "maxFontSize": 76, "maxLines": 4, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.heading", "fontSize": 58, "fontWeight": "700", "lineHeight": 1.22, "align": "left"},
                        "content": {"text": "\"Great creative systems scale taste, never clutter.\""},
                    },
                    {
                        "id": "lyr_subtext",
                        "type": "text",
                        "role": "subtext",
                        "priority": 3,
                        "visible": True,
                        "geometry": {"x": 72, "y": 1120, "width": 936, "height": 64, "rotation": 0, "opacity": 0.85, "zIndex": 4},
                        "constraints": {"minFontSize": 18, "maxFontSize": 28, "maxLines": 1, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.body", "fontSize": 24, "fontWeight": "600", "lineHeight": 1.3, "align": "left"},
                        "content": {"text": "Creator Engine Design Systems Team"},
                    },
                ],
                "provenance": {"sourceTemplateId": "tpl_editorial_quote", "contentHash": "placeholder_0006"},
            },
        },
        {
            "templateId": "tpl_webinar_invite",
            "name": "Live Event / Webinar Banner (16:9)",
            "category": "events",
            "description": "16:9 executive event announcement with session tag, headline, date/time line, and registration button.",
            "scene": {
                "schemaVersion": "1.0.0",
                "id": "scn_tpl_webinar",
                "kind": "graphic",
                "brandVersionId": "bv_default",
                "canvas": {
                    "width": 1920,
                    "height": 1080,
                    "aspectRatio": "16:9",
                    "fps": 30,
                    "durationMs": 0,
                    "background": {"type": "solid", "value": "$dna.color.background"},
                    "safeZonePreset": "square_clean",
                },
                "layers": [
                    {
                        "id": "lyr_logo",
                        "type": "logo_slot",
                        "role": "brand_logo",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 96, "y": 72, "width": 180, "height": 60, "rotation": 0, "opacity": 1.0, "zIndex": 1},
                        "constraints": {"preserveAspect": True, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.surface"},
                        "content": {"text": "BRAND", "assetId": None},
                    },
                    {
                        "id": "lyr_kicker",
                        "type": "text",
                        "role": "kicker",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 96, "y": 210, "width": 900, "height": 54, "rotation": 0, "opacity": 1.0, "zIndex": 2},
                        "constraints": {"minFontSize": 20, "maxFontSize": 32, "maxLines": 1, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.accent", "fontFamily": "$dna.font.caption", "fontSize": 26, "fontWeight": "700", "lineHeight": 1.2, "align": "left"},
                        "content": {"text": "LIVE EXECUTIVE BRIEFING · THURSDAY 11:00 EST"},
                    },
                    {
                        "id": "lyr_headline",
                        "type": "text",
                        "role": "headline",
                        "priority": 1,
                        "visible": True,
                        "geometry": {"x": 96, "y": 290, "width": 1520, "height": 260, "rotation": 0, "opacity": 1.0, "zIndex": 3},
                        "constraints": {"minFontSize": 40, "maxFontSize": 96, "maxLines": 2, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.heading", "fontSize": 82, "fontWeight": "800", "lineHeight": 1.12, "align": "left"},
                        "content": {"text": "Architecting Modern Brand Production Pipelines"},
                    },
                    {
                        "id": "lyr_subtext",
                        "type": "text",
                        "role": "subtext",
                        "priority": 3,
                        "visible": True,
                        "geometry": {"x": 96, "y": 590, "width": 1300, "height": 110, "rotation": 0, "opacity": 0.9, "zIndex": 4},
                        "constraints": {"minFontSize": 20, "maxFontSize": 36, "maxLines": 2, "lockBrandToken": True},
                        "style": {"fill": "$dna.color.text_primary", "fontFamily": "$dna.font.body", "fontSize": 32, "fontWeight": "400", "lineHeight": 1.35, "align": "left"},
                        "content": {"text": "Live Q&A covering deterministic reflow, audio mastering, and campaign automation."},
                    },
                    {
                        "id": "lyr_cta_bg",
                        "type": "rect",
                        "role": "cta_container",
                        "priority": 2,
                        "visible": True,
                        "geometry": {"x": 96, "y": 790, "width": 360, "height": 84, "rotation": 0, "opacity": 1.0, "zIndex": 5},
                        "constraints": {"lockBrandToken": True},
                        "style": {"fill": "$dna.color.primary"},
                        "content": {"text": "Reserve Seat"},
                    },
                ],
                "provenance": {"sourceTemplateId": "tpl_webinar_invite", "contentHash": "placeholder_0007"},
            },
        },
    ]

    from engines.reflow.template_catalog import CURATED_ECOSYSTEM_TEMPLATES

    for cur in CURATED_ECOSYSTEM_TEMPLATES:
        templates.append(
            {
                "templateId": cur["id"],
                "name": cur["name"],
                "category": cur.get("category", "General"),
                "industry": cur.get("industry", "Creative"),
                "aspectRatio": cur.get("aspectRatio", "1:1"),
                "description": cur.get("description", ""),
                "scene": cur["scene"],
            }
        )

    for item in templates:
        item["scene"]["provenance"]["contentHash"] = compute_scene_hash(item["scene"])
        validate_scene_graph(item["scene"])
    return templates


def _resolve_color_token(token: Optional[str], brand_dna: Optional[BrandDNAV1], fallback: str = "#0B1220") -> str:
    if not token:
        return fallback
    if token.startswith("#"):
        return token
    if brand_dna and token.startswith("$dna.color."):
        role = token.split(".")[-1]
        palette_dict = brand_dna.deterministicRules.palette.model_dump()
        if role in palette_dict:
            return str(palette_dict[role])
    defaults = {
        "$dna.color.primary": "#0057FF",
        "$dna.color.secondary": "#20232E",
        "$dna.color.accent": "#00C8E8",
        "$dna.color.background": "#0B1220",
        "$dna.color.surface": "#151D2B",
        "$dna.color.text_primary": "#F7F9FC",
        "$dna.color.text_inverse": "#0B1220",
    }
    return defaults.get(token, fallback)


def _estimate_lines(text: str, font_size: float, box_width: float) -> int:
    if not text:
        return 1
    avg_char_px = max(6.0, font_size * 0.54)
    chars_per_line = max(8, int(box_width / avg_char_px))
    words = text.split()
    lines = 1
    cur = 0
    for w in words:
        needed = len(w) if cur == 0 else len(w) + 1
        if cur + needed <= chars_per_line:
            cur += needed
        else:
            lines += 1
            cur = len(w)
    return lines


def _fit_text_height(
    text: str,
    max_width: float,
    min_fs: float,
    max_fs: float,
    max_lines: int,
    line_height: float,
    max_height: float,
) -> Tuple[float, float]:
    """Binary search / step fit fontSize inside [min_fs, max_fs] so wrapped lines fit cleanly."""
    best_fs = min_fs
    for candidate in range(int(max_fs), int(min_fs) - 1, -2):
        lines = _estimate_lines(text, float(candidate), max_width)
        needed_h = lines * candidate * line_height
        if lines <= max_lines and needed_h <= max_height:
            best_fs = float(candidate)
            return best_fs, max(candidate * line_height, math.ceil(needed_h))
    lines = _estimate_lines(text, best_fs, max_width)
    return best_fs, min(max_height, max(best_fs * line_height, math.ceil(lines * best_fs * line_height)))


def _default_safe_zone_for_aspect(aspect_ratio: str) -> str:
    return {
        "1:1": "square_clean",
        "4:5": "ig_story",
        "3:4": "print_poster",
        "9:16": "tiktok_reels",
        "16:9": "landscape_web",
        "1.91:1": "landscape_web",
        "1.75:1": "business_card",
        "21:9": "landscape_web",
        "custom": "square_clean",
    }.get(aspect_ratio, "square_clean")


def list_adaptive_format_profiles() -> List[Dict[str, Any]]:
    """Return all supported adaptive layout format profiles with safe zone specs."""
    out: List[Dict[str, Any]] = []
    for prof in ADAPTIVE_FORMAT_PROFILES.values():
        sz = PLATFORM_SAFE_ZONES.get(prof["safeZonePreset"], PLATFORM_SAFE_ZONES["square_clean"])
        out.append({**prof, "safeZoneInsets": dict(sz)})
    return out


def _resolve_format_target(
    target_aspect: str,
    *,
    target_format: Optional[str] = None,
    target_safe_zone: Optional[str] = None,
    custom_width: Optional[int] = None,
    custom_height: Optional[int] = None,
    current_width: Optional[int] = None,
    current_height: Optional[int] = None,
) -> Tuple[str, int, int, str, Dict[str, Any]]:
    fmt_spec: Dict[str, Any] = {}
    eff_aspect = target_aspect or "1:1"
    if target_format:
        if target_format not in ADAPTIVE_FORMAT_PROFILES:
            raise ValueError(f"Unsupported target_format '{target_format}'")
        fmt_spec = dict(ADAPTIVE_FORMAT_PROFILES[target_format])
        eff_aspect = str(fmt_spec["aspectRatio"])

    if eff_aspect == "custom":
        raw_w = int(custom_width or current_width or fmt_spec.get("width") or 1080)
        raw_h = int(custom_height or current_height or fmt_spec.get("height") or 1080)
        target_w = max(240, min(4096, raw_w - (raw_w % 2)))
        target_h = max(240, min(4096, raw_h - (raw_h % 2)))
        safe_zone = target_safe_zone or str(fmt_spec.get("safeZonePreset") or "square_clean")
    else:
        if eff_aspect not in PRESET_DIMENSIONS:
            raise ValueError(f"Unsupported target_aspect '{eff_aspect}'")
        if fmt_spec and fmt_spec.get("width") and fmt_spec.get("height"):
            target_w = int(fmt_spec["width"])
            target_h = int(fmt_spec["height"])
        else:
            target_w, target_h = PRESET_DIMENSIONS[eff_aspect]
        safe_zone = target_safe_zone or str(fmt_spec.get("safeZonePreset") or _default_safe_zone_for_aspect(eff_aspect))

    if safe_zone not in PLATFORM_SAFE_ZONES:
        raise ValueError(f"Unsupported target_safe_zone '{safe_zone}'")
    return eff_aspect, target_w, target_h, safe_zone, fmt_spec


def reflow_scene_graph(
    scene_input: Dict[str, Any] | SceneGraphV1,
    target_aspect: str = "1:1",
    target_safe_zone: Optional[str] = None,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    target_format: Optional[str] = None,
    custom_width: Optional[int] = None,
    custom_height: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Execute the deterministic 5-stage Cross-Format Adaptive Layout Reflow Solver.
    Supports Square, Portrait, Story, Reel, YouTube Thumbnail, Landscape Ad,
    Presentation Slide, and Custom WxH dimensions while preserving visual hierarchy,
    safe zones, text readability, hero/logo aspect ratios, and BrandDNA contrast.
    """
    scene_model = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    scene_data = scene_model.model_dump()

    brand_dna: Optional[BrandDNAV1] = None
    if brand_dna_input is not None:
        brand_dna = (
            brand_dna_input
            if isinstance(brand_dna_input, BrandDNAV1)
            else validate_brand_dna(brand_dna_input)
        )

    eff_aspect, target_w, target_h, safe_zone, fmt_spec = _resolve_format_target(
        target_aspect,
        target_format=target_format,
        target_safe_zone=target_safe_zone,
        custom_width=custom_width,
        custom_height=custom_height,
        current_width=scene_data["canvas"].get("width"),
        current_height=scene_data["canvas"].get("height"),
    )

    insets = PLATFORM_SAFE_ZONES[safe_zone]
    cta_reserved_bottom = float(fmt_spec.get("ctaReservedBottom") or 0.0)
    safe_x = float(insets["left"])
    safe_y = float(insets["top"])
    safe_w = max(180.0, float(target_w - insets["left"] - insets["right"]))
    safe_h = max(180.0, float(target_h - insets["top"] - insets["bottom"] - cta_reserved_bottom * 0.25))

    layers: List[Dict[str, Any]] = scene_data["layers"]
    bg_hex = _resolve_color_token(scene_data["canvas"]["background"]["value"], brand_dna, "#101116")

    # Stage 1 & 2: Orientation regime and hero/copy macro regions
    is_landscape = target_w > target_h * 1.15
    dim_scale = min(1.35, max(0.65, min(target_w, target_h) / 1080.0))
    hero_layers = [l for l in layers if l.get("visible", True) and l["role"] == "hero_media"]
    bg_layers = [l for l in layers if l.get("visible", True) and l["role"] == "background_media"]
    logo_layers = [l for l in layers if l.get("visible", True) and l["role"] == "brand_logo"]

    for bg in bg_layers:
        bg["geometry"]["x"] = 0.0
        bg["geometry"]["y"] = 0.0
        bg["geometry"]["width"] = float(target_w)
        bg["geometry"]["height"] = float(target_h)

    cursor_y = safe_y
    copy_x = safe_x
    copy_w = safe_w

    # Stage 3: Logo placement within clear-space & minWidthPx governance
    min_logo_w = float(brand_dna.deterministicRules.logoGovernance.minWidthPx) if brand_dna else 96.0
    if logo_layers:
        logo = logo_layers[0]
        orig_w = max(1.0, float(logo["geometry"]["width"]))
        orig_h = max(1.0, float(logo["geometry"]["height"]))
        aspect = orig_w / orig_h
        new_w = max(min(safe_w * 0.4, min_logo_w), min(safe_w * 0.24, orig_w))
        new_h = max(32.0, round(new_w / aspect, 1))
        logo["geometry"]["x"] = round(safe_x, 1)
        logo["geometry"]["y"] = round(cursor_y, 1)
        logo["geometry"]["width"] = round(new_w, 1)
        logo["geometry"]["height"] = round(new_h, 1)
        cursor_y += new_h + round(20.0 * dim_scale, 1)

    # Stage 3b: Hero media placement preserving original aspect ratio cleanly
    if hero_layers:
        hero = hero_layers[0]
        orig_w = max(1.0, float(hero["geometry"]["width"]))
        orig_h = max(1.0, float(hero["geometry"]["height"]))
        hero_aspect = orig_w / orig_h
        if is_landscape:
            copy_w = round(safe_w * 0.52 - 16.0, 1)
            media_w = safe_w - copy_w - 28.0
            media_h = min(safe_h, media_w / hero_aspect)
            if media_h > safe_h:
                media_h = safe_h
                media_w = media_h * hero_aspect
            hero["geometry"]["x"] = round(safe_x + copy_w + 28.0, 1)
            hero["geometry"]["y"] = round(safe_y + (safe_h - media_h) / 2.0, 1)
            hero["geometry"]["width"] = round(media_w, 1)
            hero["geometry"]["height"] = round(media_h, 1)
        else:
            max_hero_h = round((safe_h - (cursor_y - safe_y)) * 0.40, 1)
            media_w = safe_w
            media_h = media_w / hero_aspect
            if media_h > max_hero_h:
                media_h = max(120.0, max_hero_h)
                media_w = min(safe_w, media_h * hero_aspect)
            hero["geometry"]["x"] = round(safe_x + (safe_w - media_w) / 2.0, 1)
            hero["geometry"]["y"] = round(cursor_y, 1)
            hero["geometry"]["width"] = round(media_w, 1)
            hero["geometry"]["height"] = round(media_h, 1)
            cursor_y += media_h + round(22.0 * dim_scale, 1)

    # Stage 4 & 5: Ordered vertical copy + CTA stack with collision prevention & readability
    stack_order = ["kicker", "headline", "subtext", "cta_container", "cta_text", "disclaimer"]
    ordered_fg = []
    for role_name in stack_order:
        for l in layers:
            if l.get("visible", True) and l["role"] == role_name and l["type"] != "group":
                ordered_fg.append(l)

    gap_px = round(max(12.0, 22.0 * dim_scale), 1)
    max_bottom = safe_y + safe_h
    fmt_min_hl = float(fmt_spec.get("minHeadlinePx") or 28.0)
    fmt_min_body = float(fmt_spec.get("minBodyPx") or 14.0)
    cta_box_geom: Optional[Dict[str, float]] = None
    cta_bg_hex: str = bg_hex

    for idx, layer in enumerate(ordered_fg):
        geom = layer["geometry"]
        constraints = layer.get("constraints") or {}
        style = layer.setdefault("style", {})
        content = layer.get("content") or {}
        role = layer["role"]

        remaining_layers = max(1, len(ordered_fg) - idx)
        avail_h = max(36.0, (max_bottom - cursor_y) - (remaining_layers - 1) * gap_px)

        if role == "cta_text" and cta_box_geom is not None:
            text_val = content.get("text") or "Learn More"
            fs = min(28.0, max(16.0, round(20.0 * dim_scale, 1)))
            style["fontSize"] = fs
            geom["x"] = cta_box_geom["x"]
            geom["y"] = round(cta_box_geom["y"] + max(6.0, (cta_box_geom["height"] - fs * 1.2) / 2.0), 1)
            geom["width"] = cta_box_geom["width"]
            geom["height"] = round(min(cta_box_geom["height"] - 8.0, max(24.0, fs * 1.3)), 1)
            style.setdefault("align", "center")
            fg_hex = _resolve_color_token(style.get("fill"), brand_dna, "#F0F0F6")
            if contrast_ratio(fg_hex, cta_bg_hex) < 4.5:
                c_dark = contrast_ratio("#101116", cta_bg_hex)
                c_light = contrast_ratio("#FFFFFF", cta_bg_hex)
                if brand_dna:
                    c_prim = contrast_ratio(brand_dna.deterministicRules.palette.text_primary, cta_bg_hex)
                    c_inv = contrast_ratio(brand_dna.deterministicRules.palette.text_inverse, cta_bg_hex)
                    style["fill"] = "$dna.color.text_primary" if c_prim >= c_inv else "$dna.color.text_inverse"
                else:
                    style["fill"] = "#FFFFFF" if c_light >= c_dark else "#101116"
            continue

        if layer["type"] == "text":
            text_val = content.get("text") or ""
            base_min = fmt_min_hl * dim_scale if role == "headline" else (fmt_min_body * dim_scale if role == "subtext" else 14.0)
            min_fs = float(constraints.get("minFontSize") or round(max(14.0, min(base_min, 56.0)), 1))
            max_fs = float(constraints.get("maxFontSize") or (round(76.0 * dim_scale, 1) if role == "headline" else round(30.0 * dim_scale, 1)))
            if min_fs > max_fs:
                min_fs = max(14.0, max_fs * 0.6)
            max_lines = int(constraints.get("maxLines") or (3 if role == "headline" else 2))
            lh = float(style.get("lineHeight") or 1.2)
            slot_cap = min(avail_h, 300.0 if role == "headline" else 140.0)

            fitted_fs, fitted_h = _fit_text_height(
                text=text_val,
                max_width=copy_w,
                min_fs=min_fs,
                max_fs=max_fs,
                max_lines=max_lines,
                line_height=lh,
                max_height=slot_cap,
            )
            style["fontSize"] = fitted_fs
            geom["x"] = round(copy_x, 1)
            geom["y"] = round(cursor_y, 1)
            geom["width"] = round(copy_w, 1)
            geom["height"] = round(min(avail_h, max(fitted_h, fitted_fs * lh)), 1)

            fg_hex = _resolve_color_token(style.get("fill"), brand_dna, "#F0F0F6")
            if contrast_ratio(fg_hex, bg_hex) < 3.0 and brand_dna:
                c_prim = contrast_ratio(brand_dna.deterministicRules.palette.text_primary, bg_hex)
                c_inv = contrast_ratio(brand_dna.deterministicRules.palette.text_inverse, bg_hex)
                style["fill"] = "$dna.color.text_primary" if c_prim >= c_inv else "$dna.color.text_inverse"
        else:
            box_w = min(copy_w, max(200.0, float(geom.get("width", 280.0))))
            box_h = min(avail_h, max(48.0, float(geom.get("height", 64.0))))
            geom["x"] = round(copy_x, 1)
            geom["y"] = round(cursor_y, 1)
            geom["width"] = round(box_w, 1)
            geom["height"] = round(box_h, 1)
            if role == "cta_container":
                cta_box_geom = dict(geom)
                cta_bg_hex = _resolve_color_token(style.get("fill"), brand_dna, "#7650D7")

        cursor_y = geom["y"] + geom["height"] + gap_px

    scene_data["canvas"]["width"] = target_w
    scene_data["canvas"]["height"] = target_h
    scene_data["canvas"]["aspectRatio"] = eff_aspect
    scene_data["canvas"]["safeZonePreset"] = safe_zone
    if target_format:
        scene_data["canvas"]["formatProfile"] = target_format
    scene_data["provenance"]["contentHash"] = compute_scene_hash(scene_data)

    return validate_scene_graph(scene_data).model_dump()


def adapt_scene_across_formats(
    scene_input: Dict[str, Any] | SceneGraphV1,
    formats: Optional[List[str]] = None,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    custom_width: Optional[int] = None,
    custom_height: Optional[int] = None,
) -> Dict[str, Any]:
    """Generate coordinated adapted variants across multiple target format profiles."""
    from engines.quality.quality_gate import evaluate_scene_quality

    chosen = formats or [
        "square_post",
        "portrait_post",
        "story",
        "reel",
        "youtube_thumbnail",
        "landscape_ad",
        "presentation_slide",
    ]
    variants: List[Dict[str, Any]] = []
    for fmt in chosen:
        adapted = reflow_scene_graph(
            scene_input,
            target_aspect="custom" if fmt == "custom" else ADAPTIVE_FORMAT_PROFILES[fmt]["aspectRatio"],
            brand_dna_input=brand_dna_input,
            target_format=fmt,
            custom_width=custom_width,
            custom_height=custom_height,
        )
        qg = evaluate_scene_quality(adapted, brand_dna_input)
        adapted["provenance"]["qualityGateScore"] = qg["score"]
        variants.append({
            "format": fmt,
            "label": ADAPTIVE_FORMAT_PROFILES[fmt]["label"],
            "width": adapted["canvas"]["width"],
            "height": adapted["canvas"]["height"],
            "aspect_ratio": adapted["canvas"]["aspectRatio"],
            "safe_zone_preset": adapted["canvas"]["safeZonePreset"],
            "quality_score": qg["score"],
            "quality_passed": qg["passed"],
            "blocking_count": qg["blocking_count"],
            "warning_count": qg["warning_count"],
            "scene": adapted,
        })
    return {
        "variant_count": len(variants),
        "variants": variants,
    }
