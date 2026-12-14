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
from engines.shared_contracts import PLATFORM_SAFE_ZONES, PRESET_DIMENSIONS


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
    ]

    for item in templates:
        item["scene"]["provenance"]["contentHash"] = compute_scene_hash(item["scene"])
        validate_scene_graph(item["scene"])
    return templates


def _resolve_color_token(token: Optional[str], brand_dna: Optional[BrandDNAV1], fallback: str = "#101116") -> str:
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
        "$dna.color.primary": "#7650D7",
        "$dna.color.secondary": "#20232E",
        "$dna.color.accent": "#49D5DF",
        "$dna.color.background": "#101116",
        "$dna.color.surface": "#191B24",
        "$dna.color.text_primary": "#F0F0F6",
        "$dna.color.text_inverse": "#101116",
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
        "9:16": "tiktok_reels",
        "16:9": "landscape_web",
        "1.91:1": "landscape_web",
    }.get(aspect_ratio, "square_clean")


def reflow_scene_graph(
    scene_input: Dict[str, Any] | SceneGraphV1,
    target_aspect: str,
    target_safe_zone: Optional[str] = None,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
) -> Dict[str, Any]:
    """
    Execute the deterministic 5-stage Cross-Format Layout Reflow Solver.
    Preserves aspect ratios on media/logos, enforces safe zones, fits wrapped copy,
    resolves vertical stack collisions, and repairs WCAG contrast when BrandDNA is provided.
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

    if target_aspect not in PRESET_DIMENSIONS:
        raise ValueError(f"Unsupported target_aspect '{target_aspect}'")

    target_w, target_h = PRESET_DIMENSIONS[target_aspect]
    safe_zone = target_safe_zone or _default_safe_zone_for_aspect(target_aspect)
    if safe_zone not in PLATFORM_SAFE_ZONES:
        raise ValueError(f"Unsupported target_safe_zone '{safe_zone}'")

    insets = PLATFORM_SAFE_ZONES[safe_zone]
    safe_x = float(insets["left"])
    safe_y = float(insets["top"])
    safe_w = max(240.0, float(target_w - insets["left"] - insets["right"]))
    safe_h = max(240.0, float(target_h - insets["top"] - insets["bottom"]))

    layers: List[Dict[str, Any]] = scene_data["layers"]
    bg_hex = _resolve_color_token(scene_data["canvas"]["background"]["value"], brand_dna, "#101116")

    # Stage 1 & 2: Orientation regime and hero/copy macro regions
    is_landscape = target_w > target_h * 1.15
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
        new_w = max(min_logo_w, min(safe_w * 0.24, orig_w))
        new_h = max(36.0, round(new_w / aspect, 1))
        logo["geometry"]["x"] = round(safe_x, 1)
        logo["geometry"]["y"] = round(cursor_y, 1)
        logo["geometry"]["width"] = round(new_w, 1)
        logo["geometry"]["height"] = round(new_h, 1)
        cursor_y += new_h + 24.0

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
            max_hero_h = round((safe_h - (cursor_y - safe_y)) * 0.42, 1)
            media_w = safe_w
            media_h = media_w / hero_aspect
            if media_h > max_hero_h:
                media_h = max(140.0, max_hero_h)
                media_w = min(safe_w, media_h * hero_aspect)
            hero["geometry"]["x"] = round(safe_x + (safe_w - media_w) / 2.0, 1)
            hero["geometry"]["y"] = round(cursor_y, 1)
            hero["geometry"]["width"] = round(media_w, 1)
            hero["geometry"]["height"] = round(media_h, 1)
            cursor_y += media_h + 28.0

    # Stage 4 & 5: Ordered vertical copy + CTA stack with collision prevention and WCAG contrast fix
    stack_order = ["kicker", "headline", "subtext", "cta_container", "cta_text", "disclaimer"]
    ordered_fg = []
    for role_name in stack_order:
        for l in layers:
            if l.get("visible", True) and l["role"] == role_name and l["type"] != "group":
                ordered_fg.append(l)

    gap_px = 24.0
    max_bottom = safe_y + safe_h

    for idx, layer in enumerate(ordered_fg):
        geom = layer["geometry"]
        constraints = layer.get("constraints") or {}
        style = layer.setdefault("style", {})
        content = layer.get("content") or {}
        role = layer["role"]

        remaining_layers = max(1, len(ordered_fg) - idx)
        avail_h = max(44.0, (max_bottom - cursor_y) - (remaining_layers - 1) * gap_px)

        if layer["type"] == "text":
            text_val = content.get("text") or ""
            min_fs = float(constraints.get("minFontSize") or (28 if role == "headline" else 14))
            max_fs = float(constraints.get("maxFontSize") or (72 if role == "headline" else 30))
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

            # Auto-repair WCAG contrast if text vs canvas background fails 3.0:1
            fg_hex = _resolve_color_token(style.get("fill"), brand_dna, "#F0F0F6")
            if contrast_ratio(fg_hex, bg_hex) < 3.0 and brand_dna:
                c_prim = contrast_ratio(brand_dna.deterministicRules.palette.text_primary, bg_hex)
                c_inv = contrast_ratio(brand_dna.deterministicRules.palette.text_inverse, bg_hex)
                style["fill"] = "$dna.color.text_primary" if c_prim >= c_inv else "$dna.color.text_inverse"
        else:
            box_w = min(copy_w, max(220.0, float(geom.get("width", 280.0))))
            box_h = min(avail_h, max(52.0, float(geom.get("height", 64.0))))
            geom["x"] = round(copy_x, 1)
            geom["y"] = round(cursor_y, 1)
            geom["width"] = round(box_w, 1)
            geom["height"] = round(box_h, 1)

        cursor_y = geom["y"] + geom["height"] + gap_px

    scene_data["canvas"]["width"] = target_w
    scene_data["canvas"]["height"] = target_h
    scene_data["canvas"]["aspectRatio"] = target_aspect
    scene_data["canvas"]["safeZonePreset"] = safe_zone
    scene_data["provenance"]["contentHash"] = compute_scene_hash(scene_data)

    return validate_scene_graph(scene_data).model_dump()
