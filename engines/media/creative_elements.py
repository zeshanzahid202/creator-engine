"""
Creator Engine — Clean-Room Creative Elements Library (`engines.media.creative_elements`)
Provides 48 original, searchable, editable CC0-1.0 creative elements across 9 categories:
  1. icons_vectors          (Icons & Vectors)
  2. shapes_illustrations   (Shapes & Illustrations)
  3. lines_frames           (Lines & Frames)
  4. patterns_textures      (Patterns & Textures)
  5. backgrounds            (Backgrounds)
  6. gradients              (Gradients)
  7. stickers               (Stickers)
  8. decorative             (Decorative Elements)
  9. typography_compositions (Editable Multi-Layer Typography Compositions)

Every element generates both crisp vector SVG and deterministic OpenCV raster PNG
artifacts without external network downloads or proprietary dependencies.
"""

from __future__ import annotations

import hashlib
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from engines.reflow.vector_ops import parse_svg_path_to_polygons


ELEMENT_CATEGORIES: List[Dict[str, str]] = [
    {"id": "icons_vectors", "label": "Icons & Vectors"},
    {"id": "shapes_illustrations", "label": "Shapes & Illustrations"},
    {"id": "lines_frames", "label": "Lines & Frames"},
    {"id": "patterns_textures", "label": "Patterns & Textures"},
    {"id": "backgrounds", "label": "Backgrounds"},
    {"id": "gradients", "label": "Gradients"},
    {"id": "stickers", "label": "Stickers"},
    {"id": "decorative", "label": "Decorative Elements"},
    {"id": "typography_compositions", "label": "Typography Compositions"},
]

_CAT_LABELS = {c["id"]: c["label"] for c in ELEMENT_CATEGORIES}


def _hex_to_bgr(hex_color: str) -> Tuple[int, int, int]:
    c = (hex_color or "#111110").strip().lstrip("#")
    if len(c) != 6:
        return (16, 17, 17)
    return (int(c[4:6], 16), int(c[2:4], 16), int(c[0:2], 16))


def _make_item(
    element_id: str,
    title: str,
    category: str,
    *,
    width: int = 480,
    height: int = 480,
    style_tag: str = "minimal",
    palette: Tuple[str, str, str] = ("#1D4ED8", "#0F172A", "#F8FAFC"),
    tags: Optional[List[str]] = None,
    editable_path: Optional[str] = None,
    default_role: str = "decorative",
    layers_spec: Optional[List[Dict[str, Any]]] = None,
    badge_text: Optional[str] = None,
    subtitle_text: Optional[str] = None,
    render_kind: str = "vector",
) -> Dict[str, Any]:
    orient = "square" if abs(width - height) <= 40 else ("landscape" if width > height else "portrait")
    return {
        "id": element_id,
        "title": title,
        "category": category,
        "category_label": _CAT_LABELS[category],
        "style_tag": style_tag,
        "orientation": orient,
        "width": width,
        "height": height,
        "palette": list(palette),
        "primary_color": palette[0],
        "secondary_color": palette[1],
        "accent_color": palette[2],
        "default_role": default_role,
        "editable_path": editable_path,
        "layers_spec": layers_spec,
        "badge_text": badge_text,
        "subtitle_text": subtitle_text,
        "render_kind": render_kind,
        "tags": tags or [],
        "license": "CC0-1.0",
        "license_name": "Creative Commons Zero 1.0 (Commercial & Attribution-Free)",
        "author": "Creator Engine Atelier",
        "source": "Creator Engine Clean-Room Elements",
        "commercial_use": True,
        "preview_url": f"/api/v1/elements/{element_id}/preview",
        "svg_preview_url": f"/api/v1/elements/{element_id}/preview?format=svg",
    }


CREATIVE_ELEMENTS_CATALOG: List[Dict[str, Any]] = [
    # 1. Icons & Vectors (6)
    _make_item(
        "el_vec_rocket",
        "Launch Rocket Crest",
        "icons_vectors",
        style_tag="tech",
        palette=("#2563EB", "#0F172A", "#38BDF8"),
        tags=["rocket", "launch", "startup", "vector", "growth"],
        editable_path="M 240 40 C 300 95 330 185 330 270 L 385 335 L 310 340 L 290 380 L 190 380 L 170 340 L 95 335 L 150 270 C 150 185 180 95 240 40 Z",
        render_kind="path_badge",
    ),
    _make_item(
        "el_vec_verified_shield",
        "Trust Shield Mark",
        "icons_vectors",
        style_tag="minimal",
        palette=("#10B981", "#064E3B", "#ECFDF5"),
        tags=["shield", "security", "trust", "verified", "compliance"],
        editable_path="M 240 36 L 408 102 L 408 242 C 408 338 336 410 240 444 C 144 410 72 338 72 242 L 72 102 Z",
        render_kind="path_badge",
    ),
    _make_item(
        "el_vec_spark_growth",
        "Ascent Signal Arrow",
        "icons_vectors",
        style_tag="bold",
        palette=("#6366F1", "#1E1B4B", "#A5F3FC"),
        tags=["chart", "arrow", "metrics", "analytics", "roi"],
        editable_path="M 60 360 L 175 245 L 245 305 L 375 150 L 330 150 L 330 105 L 430 105 L 430 205 L 385 205 L 385 170 L 245 360 L 175 298 L 90 390 Z",
        render_kind="path_badge",
    ),
    _make_item(
        "el_vec_play_prism",
        "Media Play Prism",
        "icons_vectors",
        style_tag="bold",
        palette=("#F43F5E", "#18181B", "#FFF1F2"),
        tags=["play", "video", "reel", "media", "motion"],
        editable_path="M 155 110 L 365 240 L 155 370 Z",
        render_kind="path_badge",
    ),
    _make_item(
        "el_vec_globe_orbit",
        "Global Network Orbit",
        "icons_vectors",
        style_tag="tech",
        palette=("#0EA5E9", "#0F172A", "#E0F2FE"),
        tags=["globe", "world", "network", "saas", "international"],
        render_kind="globe_orbit",
    ),
    _make_item(
        "el_vec_compass_node",
        "Atelier Compass Star",
        "icons_vectors",
        style_tag="luxury",
        palette=("#D97706", "#1C1917", "#FEF3C7"),
        tags=["compass", "direction", "luxury", "precision", "studio"],
        editable_path="M 240 40 L 285 195 L 440 240 L 285 285 L 240 440 L 195 285 L 40 240 L 195 195 Z",
        render_kind="path_badge",
    ),

    # 2. Shapes & Illustrations (6)
    _make_item(
        "el_shp_organic_blob",
        "Sculpted Organic Blob",
        "shapes_illustrations",
        style_tag="organic",
        palette=("#E07A5F", "#3D405B", "#F4F1DE"),
        tags=["blob", "organic", "minimal", "fashion", "lifestyle"],
        editable_path="M 245 48 C 345 42 428 115 432 215 C 436 318 355 425 238 430 C 132 435 55 352 48 250 C 42 152 135 54 245 48 Z",
        render_kind="path_fill",
    ),
    _make_item(
        "el_shp_iso_cubes",
        "Isometric Modular Cubes",
        "shapes_illustrations",
        style_tag="tech",
        palette=("#2563EB", "#1E293B", "#60A5FA"),
        tags=["isometric", "3d", "cube", "architecture", "saas"],
        render_kind="iso_cubes",
    ),
    _make_item(
        "el_shp_editorial_arch",
        "Architectural Portal Arch",
        "shapes_illustrations",
        style_tag="editorial",
        width=480,
        height=600,
        palette=("#B45309", "#292524", "#F5EBE0"),
        tags=["arch", "portal", "window", "luxury", "real estate"],
        editable_path="M 80 540 L 80 240 C 80 120 152 60 240 60 C 328 60 400 120 400 240 L 400 540 Z",
        render_kind="arch_portal",
    ),
    _make_item(
        "el_shp_product_pedestal",
        "Studio Podium Stage",
        "shapes_illustrations",
        style_tag="luxury",
        palette=("#475569", "#0F172A", "#CBD5E1"),
        tags=["podium", "product", "pedestal", "ecommerce", "showcase"],
        render_kind="pedestal",
    ),
    _make_item(
        "el_shp_device_frame",
        "Editorial Browser Frame",
        "shapes_illustrations",
        style_tag="tech",
        width=640,
        height=440,
        palette=("#3B82F6", "#111827", "#E5E7EB"),
        tags=["mockup", "frame", "ui", "saas", "browser"],
        render_kind="device_frame",
    ),
    _make_item(
        "el_shp_geometric_monolith",
        "Split Bauhaus Monolith",
        "shapes_illustrations",
        style_tag="editorial",
        palette=("#DC2626", "#171717", "#FDE047"),
        tags=["bauhaus", "geometric", "art", "poster", "poster artwork"],
        render_kind="bauhaus_monolith",
    ),

    # 3. Lines & Frames (5)
    _make_item(
        "el_ln_double_hairline",
        "Editorial Double Frame",
        "lines_frames",
        style_tag="luxury",
        palette=("#C9A227", "#111110", "#FAF8F4"),
        tags=["frame", "border", "luxury", "certificate", "menu"],
        render_kind="double_frame",
    ),
    _make_item(
        "el_ln_corner_crop_marks",
        "Viewfinder Corner Marks",
        "lines_frames",
        style_tag="minimal",
        palette=("#2563EB", "#111110", "#F8FAFC"),
        tags=["crop", "camera", "viewfinder", "poster", "grid"],
        render_kind="corner_marks",
    ),
    _make_item(
        "el_ln_dashed_divider",
        "Architectural Section Rule",
        "lines_frames",
        style_tag="minimal",
        width=640,
        height=160,
        palette=("#64748B", "#0F172A", "#E2E8F0"),
        tags=["divider", "rule", "line", "minimal", "newsletter"],
        render_kind="section_rule",
    ),
    _make_item(
        "el_ln_ruler_scale",
        "Precision Gauge Scale",
        "lines_frames",
        style_tag="tech",
        width=640,
        height=160,
        palette=("#0EA5E9", "#0F172A", "#BAE6FD"),
        tags=["ruler", "tick", "architecture", "engineering", "measurement"],
        render_kind="ruler_scale",
    ),
    _make_item(
        "el_ln_badge_brackets",
        "Kinetic Bracket Frame",
        "lines_frames",
        style_tag="bold",
        palette=("#EC4899", "#18181B", "#FCE7F3"),
        tags=["brackets", "quote", "frame", "callout", "social"],
        render_kind="bracket_frame",
    ),

    # 4. Patterns & Textures (5)
    _make_item(
        "el_pat_halftone_dots",
        "Editorial Halftone Matrix",
        "patterns_textures",
        style_tag="minimal",
        palette=("#334155", "#0F172A", "#94A3B8"),
        tags=["dots", "halftone", "pattern", "texture", "grid"],
        render_kind="halftone_dots",
    ),
    _make_item(
        "el_pat_iso_grid",
        "Isometric Blueprint Lattice",
        "patterns_textures",
        style_tag="tech",
        palette=("#1D4ED8", "#0B1220", "#38BDF8"),
        tags=["grid", "isometric", "blueprint", "architecture", "tech"],
        render_kind="iso_grid",
    ),
    _make_item(
        "el_pat_blueprint_mesh",
        "Modular Coordinate Grid",
        "patterns_textures",
        style_tag="tech",
        palette=("#0F766E", "#042F2E", "#5EEAD4"),
        tags=["coordinate", "blueprint", "cad", "pattern", "education"],
        render_kind="blueprint_mesh",
    ),
    _make_item(
        "el_pat_linen_grain",
        "Tactile Linen Paper Texture",
        "patterns_textures",
        style_tag="editorial",
        palette=("#D6D3CD", "#FAF8F4", "#78716C"),
        tags=["paper", "linen", "grain", "texture", "cream"],
        render_kind="linen_grain",
    ),
    _make_item(
        "el_pat_diagonal_hatch",
        "Kinetic Diagonal Hazard",
        "patterns_textures",
        style_tag="bold",
        palette=("#F59E0B", "#111827", "#FEF3C7"),
        tags=["stripes", "diagonal", "sport", "gaming", "promo"],
        render_kind="diagonal_hatch",
    ),

    # 5. Backgrounds (5)
    _make_item(
        "el_bg_obsidian_spotlight",
        "Obsidian Gallery Spotlight",
        "backgrounds",
        width=960,
        height=540,
        style_tag="luxury",
        palette=("#1D4ED8", "#0A0A0B", "#60A5FA"),
        tags=["dark", "spotlight", "stage", "luxury", "hero"],
        default_role="background_media",
        render_kind="bg_spotlight",
    ),
    _make_item(
        "el_bg_atelier_paper",
        "Warm Atelier Gallery Wall",
        "backgrounds",
        width=960,
        height=540,
        style_tag="editorial",
        palette=("#ECE7DF", "#FAF8F4", "#C9A227"),
        tags=["light", "warm", "paper", "minimal", "fashion"],
        default_role="background_media",
        render_kind="bg_atelier",
    ),
    _make_item(
        "el_bg_cobalt_depth",
        "Deep Cobalt Architectural Depth",
        "backgrounds",
        width=960,
        height=540,
        style_tag="tech",
        palette=("#0057FF", "#081229", "#00C8E8"),
        tags=["cobalt", "tech", "saas", "depth", "gradient"],
        default_role="background_media",
        render_kind="bg_cobalt_depth",
    ),
    _make_item(
        "el_bg_terracotta_warmth",
        "Sunbaked Terracotta Canvas",
        "backgrounds",
        width=960,
        height=540,
        style_tag="organic",
        palette=("#C2410C", "#2A150D", "#FDBA74"),
        tags=["warm", "food", "hospitality", "terracotta", "travel"],
        default_role="background_media",
        render_kind="bg_terracotta",
    ),
    _make_item(
        "el_bg_midnight_grid",
        "Cyber Grid Horizon Backdrop",
        "backgrounds",
        width=960,
        height=540,
        style_tag="bold",
        palette=("#7C3AED", "#090717", "#22D3EE"),
        tags=["gaming", "neon", "horizon", "grid", "synth"],
        default_role="background_media",
        render_kind="bg_midnight_grid",
    ),

    # 6. Gradients (5)
    _make_item(
        "el_grad_cobalt_horizon",
        "Electric Cobalt Silk",
        "gradients",
        width=640,
        height=640,
        style_tag="tech",
        palette=("#1D4ED8", "#0F172A", "#22D3EE"),
        tags=["gradient", "blue", "cyan", "silk", "backdrop"],
        render_kind="gradient_mesh",
    ),
    _make_item(
        "el_grad_champagne_silk",
        "Champagne Brass Satin",
        "gradients",
        width=640,
        height=640,
        style_tag="luxury",
        palette=("#D4AF37", "#1C1917", "#FDE68A"),
        tags=["gradient", "gold", "luxury", "warm", "satin"],
        render_kind="gradient_mesh",
    ),
    _make_item(
        "el_grad_emerald_aurora",
        "Emerald Clinical Aurora",
        "gradients",
        width=640,
        height=640,
        style_tag="minimal",
        palette=("#059669", "#064E3B", "#6EE7B7"),
        tags=["gradient", "green", "health", "fresh", "aurora"],
        render_kind="gradient_mesh",
    ),
    _make_item(
        "el_grad_sunset_coral",
        "Sunset Coral Wash",
        "gradients",
        width=640,
        height=640,
        style_tag="organic",
        palette=("#F97316", "#881337", "#FDE047"),
        tags=["gradient", "coral", "warm", "fashion", "travel"],
        render_kind="gradient_mesh",
    ),
    _make_item(
        "el_grad_obsidian_steel",
        "Obsidian Titanium Gloss",
        "gradients",
        width=640,
        height=640,
        style_tag="minimal",
        palette=("#475569", "#09090B", "#E2E8F0"),
        tags=["gradient", "monochrome", "dark", "architecture", "metal"],
        render_kind="gradient_mesh",
    ),

    # 7. Stickers (5)
    _make_item(
        "el_stk_new_drop",
        "New Season Drop Seal",
        "stickers",
        style_tag="bold",
        palette=("#2563EB", "#111827", "#FFFFFF"),
        tags=["new", "drop", "sticker", "fashion", "ecommerce"],
        badge_text="NEW DROP",
        subtitle_text="2026 CAPSULE",
        render_kind="sticker_seal",
    ),
    _make_item(
        "el_stk_limited_edition",
        "Limited Edition Stamp",
        "stickers",
        style_tag="luxury",
        palette=("#C9A227", "#1C1917", "#FAF8F4"),
        tags=["limited", "edition", "stamp", "luxury", "exclusive"],
        badge_text="LIMITED EDITION",
        subtitle_text="NUMBERED SERIES",
        render_kind="sticker_ribbon",
    ),
    _make_item(
        "el_stk_five_star",
        "Five-Star Proof Badge",
        "stickers",
        style_tag="bold",
        palette=("#F59E0B", "#1E293B", "#FEF3C7"),
        tags=["review", "5 star", "rating", "proof", "testimonial"],
        badge_text="5.0 RATED",
        subtitle_text="VERIFIED CLIENT",
        render_kind="sticker_seal",
    ),
    _make_item(
        "el_stk_watch_now",
        "Watch Episode Pill",
        "stickers",
        width=480,
        height=200,
        style_tag="tech",
        palette=("#EF4444", "#18181B", "#FFFFFF"),
        tags=["watch", "youtube", "reel", "video", "cta"],
        badge_text="WATCH NOW",
        subtitle_text="FULL EPISODE",
        render_kind="sticker_pill",
    ),
    _make_item(
        "el_stk_pro_certified",
        "Studio Certified Emblem",
        "stickers",
        style_tag="minimal",
        palette=("#10B981", "#0F172A", "#D1FAE5"),
        tags=["certified", "pro", "quality", "badge", "seal"],
        badge_text="PRO CERTIFIED",
        subtitle_text="QC APPROVED",
        render_kind="sticker_ribbon",
    ),

    # 8. Decorative Elements (5)
    _make_item(
        "el_dec_starburst_4",
        "Four-Point Editorial Glint",
        "decorative",
        style_tag="editorial",
        palette=("#FACC15", "#111827", "#FEF9C3"),
        tags=["star", "sparkle", "glint", "decorative", "highlight"],
        editable_path="M 240 20 Q 252 228 460 240 Q 252 252 240 460 Q 228 252 20 240 Q 228 228 240 20 Z",
        render_kind="path_badge",
    ),
    _make_item(
        "el_dec_orbital_rings",
        "Concentric Precision Rings",
        "decorative",
        style_tag="tech",
        palette=("#38BDF8", "#0F172A", "#818CF8"),
        tags=["rings", "orbit", "radar", "geometry", "tech"],
        render_kind="orbital_rings",
    ),
    _make_item(
        "el_dec_bauhaus_triad",
        "Modernist Trio Accent",
        "decorative",
        style_tag="editorial",
        palette=("#EF4444", "#171717", "#3B82F6"),
        tags=["bauhaus", "circles", "modernist", "abstract", "art"],
        render_kind="bauhaus_triad",
    ),
    _make_item(
        "el_dec_botanical_sprig",
        "Botanical Atelier Motif",
        "decorative",
        style_tag="organic",
        palette=("#15803D", "#14532D", "#BBF7D0"),
        tags=["leaf", "botanical", "organic", "food", "wellness"],
        render_kind="botanical_sprig",
    ),
    _make_item(
        "el_dec_sparkle_cluster",
        "Ambient Constellation Cluster",
        "decorative",
        style_tag="luxury",
        palette=("#EAB308", "#18181B", "#FEF08A"),
        tags=["constellation", "stars", "cluster", "holiday", "luxury"],
        render_kind="sparkle_cluster",
    ),

    # 9. Typography Compositions (6 multi-layer editable SceneGraph groups)
    _make_item(
        "el_typ_editorial_masthead",
        "Editorial Feature Masthead",
        "typography_compositions",
        width=760,
        height=320,
        style_tag="editorial",
        palette=("#D4AF37", "#141413", "#FAF8F4"),
        tags=["masthead", "headline", "typography", "editorial", "magazine"],
        badge_text="AUTUMNMONOGRAPH",
        subtitle_text="Designing Quiet Permanence",
        render_kind="type_comp",
        layers_spec=[
            {
                "type": "rect",
                "role": "decorative",
                "dx": 0,
                "dy": 0,
                "width": 160,
                "height": 6,
                "style": {"fill": "#D4AF37"},
                "content": {},
            },
            {
                "type": "text",
                "role": "kicker",
                "dx": 0,
                "dy": 22,
                "width": 720,
                "height": 34,
                "style": {"fill": "#D4AF37", "fontFamily": "Space Grotesk", "fontSize": 18, "fontWeight": "700", "letterSpacing": 2.4},
                "content": {"text": "ISSUE 09  /  ARCHITECTURAL MONOGRAPH"},
            },
            {
                "type": "text",
                "role": "headline",
                "dx": 0,
                "dy": 66,
                "width": 740,
                "height": 150,
                "style": {"fill": "#FAF8F4", "fontFamily": "Playfair Display", "fontSize": 62, "fontWeight": "700", "lineHeight": 1.08},
                "content": {"text": "Spaces Built for Quiet Permanence"},
            },
            {
                "type": "text",
                "role": "subtext",
                "dx": 0,
                "dy": 230,
                "width": 680,
                "height": 58,
                "style": {"fill": "#D6D3CD", "fontFamily": "Inter", "fontSize": 22, "fontWeight": "400", "lineHeight": 1.35},
                "content": {"text": "Crafted materials, daylight geometry, and timeless proportion."},
            },
        ],
    ),
    _make_item(
        "el_typ_sale_burst",
        "E-Commerce Seasonal Offer",
        "typography_compositions",
        width=680,
        height=300,
        style_tag="bold",
        palette=("#2563EB", "#0F172A", "#F8FAFC"),
        tags=["sale", "discount", "offer", "ecommerce", "retail"],
        badge_text="PRIVATE ARCHIVE 30% OFF",
        subtitle_text="ENDS SUNDAY NIGHT",
        render_kind="type_comp",
        layers_spec=[
            {
                "type": "rect",
                "role": "cta_container",
                "dx": 0,
                "dy": 0,
                "width": 230,
                "height": 44,
                "style": {"fill": "#2563EB", "cornerRadius": 22},
                "content": {"text": "MEMBERS ACCESS"},
            },
            {
                "type": "text",
                "role": "headline",
                "dx": 0,
                "dy": 62,
                "width": 660,
                "height": 130,
                "style": {"fill": "#F8FAFC", "fontFamily": "Bebas Neue", "fontSize": 76, "fontWeight": "700", "lineHeight": 1.02},
                "content": {"text": "ARCHIVE EDITION 30% OFF"},
            },
            {
                "type": "text",
                "role": "subtext",
                "dx": 0,
                "dy": 204,
                "width": 640,
                "height": 48,
                "style": {"fill": "#94A3B8", "fontFamily": "Plus Jakarta Sans", "fontSize": 22, "fontWeight": "600"},
                "content": {"text": "Complimentary courier dispatch on orders over $150"},
            },
        ],
    ),
    _make_item(
        "el_typ_kpi_stat_callout",
        "Metric Impact Callout Block",
        "typography_compositions",
        width=560,
        height=280,
        style_tag="tech",
        palette=("#00C8E8", "#151D2B", "#F7F9FC"),
        tags=["kpi", "stat", "infographic", "metric", "saas"],
        badge_text="3.8x FASTER",
        subtitle_text="MULTI-FORMAT CAMPAIGN TURNAROUND",
        render_kind="type_comp",
        layers_spec=[
            {
                "type": "rect",
                "role": "surface",
                "dx": 0,
                "dy": 0,
                "width": 560,
                "height": 280,
                "style": {"fill": "#151D2B", "stroke": "#00C8E8", "strokeWidth": 2, "cornerRadius": 18},
                "content": {},
            },
            {
                "type": "text",
                "role": "headline",
                "dx": 32,
                "dy": 28,
                "width": 496,
                "height": 115,
                "style": {"fill": "#00C8E8", "fontFamily": "Space Grotesk", "fontSize": 88, "fontWeight": "700", "lineHeight": 1.0},
                "content": {"text": "3.8x"},
            },
            {
                "type": "text",
                "role": "subtext",
                "dx": 32,
                "dy": 160,
                "width": 496,
                "height": 84,
                "style": {"fill": "#F7F9FC", "fontFamily": "Inter", "fontSize": 24, "fontWeight": "500", "lineHeight": 1.32},
                "content": {"text": "Faster cross-channel delivery across 12 brand formats"},
            },
        ],
    ),
    _make_item(
        "el_typ_pull_quote",
        "Editorial Pull-Quote Lockup",
        "typography_compositions",
        width=700,
        height=300,
        style_tag="editorial",
        palette=("#E11D48", "#18181B", "#FAF8F4"),
        tags=["quote", "testimonial", "editorial", "storytelling"],
        badge_text='"CRAFT AT SCALE"',
        subtitle_text="CREATIVE DIRECTOR NOTE",
        render_kind="type_comp",
        layers_spec=[
            {
                "type": "rect",
                "role": "decorative",
                "dx": 0,
                "dy": 14,
                "width": 8,
                "height": 210,
                "style": {"fill": "#E11D48", "cornerRadius": 4},
                "content": {},
            },
            {
                "type": "text",
                "role": "headline",
                "dx": 32,
                "dy": 12,
                "width": 650,
                "height": 150,
                "style": {"fill": "#FAF8F4", "fontFamily": "Fraunces", "fontSize": 42, "fontWeight": "600", "fontStyle": "italic", "lineHeight": 1.24},
                "content": {"text": '"True consistency empowers bolder creative risks on every launch."'},
            },
            {
                "type": "text",
                "role": "disclaimer",
                "dx": 32,
                "dy": 182,
                "width": 640,
                "height": 42,
                "style": {"fill": "#A1A1AA", "fontFamily": "Inter", "fontSize": 20, "fontWeight": "600"},
                "content": {"text": "Nadia Al-Mansoor  -  Principal Design Systems"},
            },
        ],
    ),
    _make_item(
        "el_typ_event_date_lockup",
        "Summit Schedule Date Block",
        "typography_compositions",
        width=640,
        height=260,
        style_tag="bold",
        palette=("#10B981", "#090D16", "#F8FAFC"),
        tags=["event", "date", "summit", "webinar", "flyer"],
        badge_text="NOV 18  |  ZURICH + LIVE",
        subtitle_text="KEYNOTE + STUDIO WORKSHOPS",
        render_kind="type_comp",
        layers_spec=[
            {
                "type": "rect",
                "role": "surface",
                "dx": 0,
                "dy": 0,
                "width": 165,
                "height": 190,
                "style": {"fill": "#10B981", "cornerRadius": 16},
                "content": {},
            },
            {
                "type": "text",
                "role": "headline",
                "dx": 20,
                "dy": 22,
                "width": 125,
                "height": 150,
                "style": {"fill": "#090D16", "fontFamily": "Syne", "fontSize": 56, "fontWeight": "800", "align": "center", "lineHeight": 1.05},
                "content": {"text": "18 NOV"},
            },
            {
                "type": "text",
                "role": "kicker",
                "dx": 196,
                "dy": 18,
                "width": 430,
                "height": 34,
                "style": {"fill": "#10B981", "fontFamily": "IBM Plex Mono", "fontSize": 18, "fontWeight": "600"},
                "content": {"text": "ANNUAL SYSTEMS FORUM"},
            },
            {
                "type": "text",
                "role": "subtext",
                "dx": 196,
                "dy": 62,
                "width": 430,
                "height": 118,
                "style": {"fill": "#F8FAFC", "fontFamily": "Plus Jakarta Sans", "fontSize": 32, "fontWeight": "700", "lineHeight": 1.22},
                "content": {"text": "Creative Engineering & Live Production"},
            },
        ],
    ),
    _make_item(
        "el_typ_chapter_opener",
        "Presentation Chapter Stamp",
        "typography_compositions",
        width=680,
        height=240,
        style_tag="minimal",
        palette=("#6366F1", "#111827", "#E2E8F0"),
        tags=["chapter", "section", "deck", "slide", "presentation"],
        badge_text="01 / MARKET ARCHITECTURE",
        subtitle_text="STRATEGIC OVERVIEW",
        render_kind="type_comp",
        layers_spec=[
            {
                "type": "text",
                "role": "kicker",
                "dx": 0,
                "dy": 0,
                "width": 200,
                "height": 90,
                "style": {"fill": "#6366F1", "fontFamily": "JetBrains Mono", "fontSize": 68, "fontWeight": "700"},
                "content": {"text": "01."},
            },
            {
                "type": "text",
                "role": "headline",
                "dx": 0,
                "dy": 96,
                "width": 660,
                "height": 90,
                "style": {"fill": "#E2E8F0", "fontFamily": "Outfit", "fontSize": 52, "fontWeight": "700"},
                "content": {"text": "Market Position & Strategy"},
            },
        ],
    ),
]

_ELEMENT_MAP: Dict[str, Dict[str, Any]] = {el["id"]: el for el in CREATIVE_ELEMENTS_CATALOG}


def list_creative_elements(
    category: str = "all",
    style: str = "all",
    orientation: str = "all",
    query: str = "",
) -> Dict[str, Any]:
    cat_norm = (category or "all").strip().lower()
    style_norm = (style or "all").strip().lower()
    orient_norm = (orientation or "all").strip().lower()
    q_norm = (query or "").strip().lower()

    results: List[Dict[str, Any]] = []
    for item in CREATIVE_ELEMENTS_CATALOG:
        if cat_norm != "all" and item["category"] != cat_norm:
            continue
        if style_norm != "all" and item["style_tag"] != style_norm:
            continue
        if orient_norm != "all" and item["orientation"] != orient_norm:
            continue
        if q_norm:
            haystack = " ".join(
                [item["id"], item["title"], item["category_label"], item["style_tag"], " ".join(item["tags"])]
            ).lower()
            if q_norm not in haystack:
                continue
        results.append(item)

    return {
        "categories": ELEMENT_CATEGORIES,
        "styles": sorted({e["style_tag"] for e in CREATIVE_ELEMENTS_CATALOG}),
        "totalCount": len(results),
        "items": results,
    }


def get_creative_element(element_id: str) -> Dict[str, Any]:
    item = _ELEMENT_MAP.get(element_id)
    if not item:
        raise KeyError(f"Unknown creative element id '{element_id}'")
    return item


def build_element_svg(element_id: str) -> str:
    """Build deterministic clean-room SVG markup for a Creative Element."""
    el = get_creative_element(element_id)
    w, h = int(el["width"]), int(el["height"])
    c1, c2, c3 = el["primary_color"], el["secondary_color"], el["accent_color"]
    kind = el["render_kind"]
    gid = hashlib.sha1(element_id.encode("utf-8")).hexdigest()[:8]

    parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "  <defs>",
        f'    <linearGradient id="g_{gid}" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'      <stop offset="0%" stop-color="{c1}"/>',
        f'      <stop offset="55%" stop-color="{c2}"/>',
        f'      <stop offset="100%" stop-color="{c3}"/>',
        "    </linearGradient>",
        f'    <radialGradient id="rg_{gid}" cx="50%" cy="38%" r="65%">',
        f'      <stop offset="0%" stop-color="{c1}" stop-opacity="0.72"/>',
        f'      <stop offset="100%" stop-color="{c2}" stop-opacity="1"/>',
        "    </radialGradient>",
        "  </defs>",
    ]

    if el.get("editable_path") and kind in ("path_badge", "path_fill", "arch_portal"):
        if kind == "path_badge":
            parts.append(f'  <rect x="16" y="16" width="{w-32}" height="{h-32}" rx="64" fill="{c2}" stroke="{c1}" stroke-width="6"/>')
            parts.append(f'  <path d="{el["editable_path"]}" fill="url(#g_{gid})" stroke="{c3}" stroke-width="5"/>')
        else:
            parts.append(f'  <path d="{el["editable_path"]}" fill="url(#g_{gid})" stroke="{c3}" stroke-width="4"/>')
    elif kind == "globe_orbit":
        cx, cy = w / 2, h / 2
        parts.extend([
            f'  <circle cx="{cx}" cy="{cy}" r="165" fill="{c2}" stroke="{c1}" stroke-width="6"/>',
            f'  <ellipse cx="{cx}" cy="{cy}" rx="88" ry="165" fill="none" stroke="{c3}" stroke-width="4"/>',
            f'  <ellipse cx="{cx}" cy="{cy}" rx="165" ry="62" fill="none" stroke="{c3}" stroke-width="4" transform="rotate(-18 {cx} {cy})"/>',
            f'  <line x1="{cx-165}" y1="{cy}" x2="{cx+165}" y2="{cy}" stroke="{c1}" stroke-width="4"/>',
            f'  <circle cx="{cx+115}" cy="{cy-95}" r="14" fill="{c3}"/>',
        ])
    elif kind == "iso_cubes":
        parts.extend([
            f'  <polygon points="240,60 390,145 240,230 90,145" fill="{c3}" stroke="{c2}" stroke-width="4"/>',
            f'  <polygon points="90,145 240,230 240,405 90,320" fill="{c1}" stroke="{c2}" stroke-width="4"/>',
            f'  <polygon points="390,145 390,320 240,405 240,230" fill="{c2}" stroke="{c3}" stroke-width="4"/>',
        ])
    elif kind == "pedestal":
        parts.extend([
            f'  <rect width="{w}" height="{h}" rx="28" fill="{c2}"/>',
            f'  <ellipse cx="240" cy="340" rx="155" ry="44" fill="{c1}"/>',
            f'  <rect x="85" y="295" width="310" height="48" fill="{c1}"/>',
            f'  <ellipse cx="240" cy="295" rx="155" ry="44" fill="{c3}"/>',
        ])
    elif kind == "device_frame":
        parts.extend([
            f'  <rect x="16" y="16" width="{w-32}" height="{h-32}" rx="20" fill="{c2}" stroke="{c1}" stroke-width="4"/>',
            f'  <rect x="16" y="16" width="{w-32}" height="52" rx="20" fill="#1F2937"/>',
            f'  <circle cx="50" cy="42" r="8" fill="#EF4444"/>',
            f'  <circle cx="76" cy="42" r="8" fill="#F59E0B"/>',
            f'  <circle cx="102" cy="42" r="8" fill="#10B981"/>',
            f'  <rect x="44" y="92" width="{w-88}" height="{h-136}" rx="12" fill="url(#g_{gid})" opacity="0.28" stroke="{c3}" stroke-width="2"/>',
        ])
    elif kind == "bauhaus_monolith":
        parts.extend([
            f'  <rect x="30" y="30" width="200" height="420" rx="16" fill="{c2}"/>',
            f'  <circle cx="240" cy="240" r="145" fill="{c1}"/>',
            f'  <rect x="240" y="240" width="180" height="180" fill="{c3}"/>',
        ])
    elif kind == "double_frame":
        parts.extend([
            f'  <rect x="18" y="18" width="{w-36}" height="{h-36}" rx="12" fill="none" stroke="{c1}" stroke-width="5"/>',
            f'  <rect x="36" y="36" width="{w-72}" height="{h-72}" rx="6" fill="none" stroke="{c3}" stroke-width="2" stroke-dasharray="10 6"/>',
        ])
    elif kind == "corner_marks":
        m = 72
        for (px, py, dx, dy) in [(24, 24, 1, 1), (w - 24, 24, -1, 1), (24, h - 24, 1, -1), (w - 24, h - 24, -1, -1)]:
            parts.append(f'  <path d="M {px + dx*m} {py} L {px} {py} L {px} {py + dy*m}" fill="none" stroke="{c1}" stroke-width="8" stroke-linecap="round"/>')
    elif kind in ("section_rule", "ruler_scale"):
        parts.append(f'  <line x1="24" y1="{h/2}" x2="{w-24}" y2="{h/2}" stroke="{c1}" stroke-width="5"/>')
        step = 28 if kind == "ruler_scale" else 48
        for x in range(32, w - 24, step):
            tick = 26 if (x // step) % 4 == 0 else 12
            parts.append(f'  <line x1="{x}" y1="{h/2 - tick}" x2="{x}" y2="{h/2}" stroke="{c3}" stroke-width="3"/>')
    elif kind == "bracket_frame":
        parts.extend([
            f'  <path d="M 110 40 L 40 40 L 40 {h-40} L 110 {h-40}" fill="none" stroke="{c1}" stroke-width="10"/>',
            f'  <path d="M {w-110} 40 L {w-40} 40 L {w-40} {h-40} L {w-110} {h-40}" fill="none" stroke="{c3}" stroke-width="10"/>',
        ])
    elif kind == "halftone_dots":
        parts.append(f'  <rect width="{w}" height="{h}" rx="20" fill="{c2}"/>')
        for y in range(36, h - 24, 44):
            for x in range(36, w - 24, 44):
                r = 3 + int(6 * ((x + y) / float(w + h)))
                parts.append(f'  <circle cx="{x}" cy="{y}" r="{r}" fill="{c3}" opacity="0.72"/>')
    elif kind in ("iso_grid", "blueprint_mesh", "diagonal_hatch"):
        parts.append(f'  <rect width="{w}" height="{h}" rx="20" fill="{c2}"/>')
        for i in range(-h, w + h, 40):
            if kind == "diagonal_hatch":
                parts.append(f'  <line x1="{i}" y1="0" x2="{i+h}" y2="{h}" stroke="{c1}" stroke-width="12" opacity="0.7"/>')
            elif kind == "iso_grid":
                parts.append(f'  <line x1="{i}" y1="0" x2="{i+h*0.6}" y2="{h}" stroke="{c1}" stroke-width="2" opacity="0.65"/>')
                parts.append(f'  <line x1="{i+h*0.6}" y1="0" x2="{i}" y2="{h}" stroke="{c3}" stroke-width="2" opacity="0.5"/>')
            else:
                if 0 <= i <= w:
                    parts.append(f'  <line x1="{i}" y1="0" x2="{i}" y2="{h}" stroke="{c1}" stroke-width="2" opacity="0.6"/>')
                if 0 <= i <= h:
                    parts.append(f'  <line x1="0" y1="{i}" x2="{w}" y2="{i}" stroke="{c3}" stroke-width="2" opacity="0.6"/>')
    elif kind == "linen_grain":
        parts.append(f'  <rect width="{w}" height="{h}" rx="20" fill="{c2}"/>')
        for k in range(20, max(w, h), 18):
            if k < w:
                parts.append(f'  <line x1="{k}" y1="0" x2="{k}" y2="{h}" stroke="{c1}" stroke-width="1.5" opacity="0.45"/>')
            if k < h:
                parts.append(f'  <line x1="0" y1="{k}" x2="{w}" y2="{k}" stroke="{c3}" stroke-width="1" opacity="0.25"/>')
    elif kind.startswith("bg_") or kind == "gradient_mesh":
        parts.extend([
            f'  <rect width="{w}" height="{h}" fill="url(#rg_{gid})"/>',
            f'  <circle cx="{int(w*0.78)}" cy="{int(h*0.26)}" r="{int(min(w,h)*0.24)}" fill="{c3}" opacity="0.24"/>',
            f'  <circle cx="{int(w*0.22)}" cy="{int(h*0.80)}" r="{int(min(w,h)*0.30)}" fill="{c1}" opacity="0.28"/>',
        ])
    elif kind.startswith("sticker_"):
        if kind == "sticker_pill":
            parts.append(f'  <rect x="20" y="28" width="{w-40}" height="{h-56}" rx="64" fill="{c2}" stroke="{c1}" stroke-width="6"/>')
        elif kind == "sticker_ribbon":
            parts.append(f'  <rect x="30" y="135" width="{w-60}" height="{h-270}" rx="24" fill="{c2}" stroke="{c1}" stroke-width="6"/>')
        else:
            parts.append(f'  <circle cx="{w/2}" cy="{h/2}" r="{min(w,h)*0.40:.1f}" fill="{c1}" stroke="{c3}" stroke-width="8"/>')
        parts.append(f'  <text x="{w/2}" y="{h/2 - 4}" text-anchor="middle" fill="{c3}" font-family="system-ui, sans-serif" font-size="34" font-weight="800">{el.get("badge_text", "BADGE")}</text>')
        if el.get("subtitle_text"):
            parts.append(f'  <text x="{w/2}" y="{h/2 + 34}" text-anchor="middle" fill="{c3}" opacity="0.85" font-family="monospace" font-size="16" font-weight="700">{el["subtitle_text"]}</text>')
    elif kind in ("orbital_rings", "bauhaus_triad", "botanical_sprig", "sparkle_cluster"):
        if kind == "orbital_rings":
            for rad, col in [(180, c1), (132, c3), (84, c1), (36, c3)]:
                parts.append(f'  <circle cx="{w/2}" cy="{h/2}" r="{rad}" fill="none" stroke="{col}" stroke-width="5"/>')
        elif kind == "bauhaus_triad":
            parts.extend([
                f'  <circle cx="155" cy="175" r="95" fill="{c1}"/>',
                f'  <rect x="195" y="195" width="190" height="190" rx="18" fill="{c3}" opacity="0.88"/>',
                f'  <polygon points="150,390 290,140 390,390" fill="{c2}" opacity="0.85"/>',
            ])
        elif kind == "botanical_sprig":
            parts.append(f'  <path d="M 240 420 Q 245 240 240 60" fill="none" stroke="{c1}" stroke-width="10" stroke-linecap="round"/>')
            for idx, y_p in enumerate([330, 260, 190, 125]):
                dir_x = 1 if idx % 2 == 0 else -1
                parts.append(f'  <ellipse cx="{240 + dir_x*70}" cy="{y_p}" rx="64" ry="26" transform="rotate({dir_x*-28} {240+dir_x*70} {y_p})" fill="{c1 if idx%2==0 else c3}" stroke="{c2}" stroke-width="3"/>')
        else:
            for (sx, sy, sr) in [(240, 240, 72), (120, 130, 38), (360, 145, 42), (135, 355, 34), (355, 340, 48)]:
                parts.append(f'  <polygon points="{sx},{sy-sr} {sx+sr*0.26},{sy-sr*0.26} {sx+sr},{sy} {sx+sr*0.26},{sy+sr*0.26} {sx},{sy+sr} {sx-sr*0.26},{sy+sr*0.26} {sx-sr},{sy} {sx-sr*0.26},{sy-sr*0.26}" fill="{c1}"/>')
    elif kind == "type_comp":
        parts.append(f'  <rect width="{w}" height="{h}" rx="20" fill="{c2}" stroke="{c1}" stroke-width="4"/>')
        parts.append(f'  <rect x="28" y="28" width="90" height="8" rx="4" fill="{c1}"/>')
        parts.append(f'  <text x="28" y="{int(h*0.48)}" fill="{c3}" font-family="Georgia, serif" font-size="38" font-weight="700">{el.get("badge_text", el["title"])}</text>')
        if el.get("subtitle_text"):
            parts.append(f'  <text x="28" y="{int(h*0.68)}" fill="{c1}" font-family="system-ui, sans-serif" font-size="20" font-weight="600">{el["subtitle_text"]}</text>')

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _render_element_bgr(element_id: str) -> np.ndarray:
    """Render deterministic clean-room BGR bitmap for raster preview and SceneGraph exports."""
    el = get_creative_element(element_id)
    w, h = int(el["width"]), int(el["height"])
    bgr1 = _hex_to_bgr(el["primary_color"])
    bgr2 = _hex_to_bgr(el["secondary_color"])
    bgr3 = _hex_to_bgr(el["accent_color"])
    kind = el["render_kind"]

    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    canvas[:, :] = bgr2

    # Base gradient backdrop when appropriate
    if kind.startswith("bg_") or kind == "gradient_mesh":
        tx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
        ty = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
        blend = 0.55 * tx + 0.45 * ty
        c1_arr = np.array(bgr1, dtype=np.float32)[None, None, :]
        c2_arr = np.array(bgr2, dtype=np.float32)[None, None, :]
        c3_arr = np.array(bgr3, dtype=np.float32)[None, None, :]
        mid = c2_arr * (1.0 - ty) + c1_arr * ty
        canvas = np.clip(mid * (1.0 - 0.55 * blend) + c3_arr * (0.55 * blend), 0, 255).astype(np.uint8)
        overlay = canvas.copy()
        cv2.circle(overlay, (int(w * 0.76), int(h * 0.28)), max(24, int(min(w, h) * 0.24)), bgr3, -1, cv2.LINE_AA)
        cv2.circle(overlay, (int(w * 0.22), int(h * 0.78)), max(24, int(min(w, h) * 0.28)), bgr1, -1, cv2.LINE_AA)
        canvas = cv2.GaussianBlur(cv2.addWeighted(canvas, 0.72, overlay, 0.28, 0), (0, 0), 22)
        return canvas

    if el.get("editable_path") and kind in ("path_badge", "path_fill", "arch_portal"):
        if kind == "path_badge":
            cv2.rectangle(canvas, (16, 16), (w - 16, h - 16), bgr1, 4, cv2.LINE_AA)
        for poly in parse_svg_path_to_polygons(el["editable_path"]):
            if len(poly) >= 3:
                arr = np.array([[int(round(px)), int(round(py))] for (px, py) in poly], dtype=np.int32)
                cv2.fillPoly(canvas, [arr], bgr1)
                cv2.polylines(canvas, [arr], True, bgr3, 3, cv2.LINE_AA)
        return canvas

    if kind == "globe_orbit":
        cx, cy = w // 2, h // 2
        cv2.circle(canvas, (cx, cy), 165, bgr1, 5, cv2.LINE_AA)
        cv2.ellipse(canvas, (cx, cy), (88, 165), 0, 0, 360, bgr3, 3, cv2.LINE_AA)
        cv2.ellipse(canvas, (cx, cy), (165, 62), -18, 0, 360, bgr3, 3, cv2.LINE_AA)
        cv2.line(canvas, (cx - 165, cy), (cx + 165, cy), bgr1, 3, cv2.LINE_AA)
        cv2.circle(canvas, (cx + 115, cy - 95), 14, bgr3, -1, cv2.LINE_AA)
    elif kind == "iso_cubes":
        p_top = np.array([[240, 60], [390, 145], [240, 230], [90, 145]], dtype=np.int32)
        p_left = np.array([[90, 145], [240, 230], [240, 405], [90, 320]], dtype=np.int32)
        p_right = np.array([[390, 145], [390, 320], [240, 405], [240, 230]], dtype=np.int32)
        cv2.fillPoly(canvas, [p_top], bgr3)
        cv2.fillPoly(canvas, [p_left], bgr1)
        cv2.fillPoly(canvas, [p_right], bgr2)
        cv2.polylines(canvas, [p_top, p_left, p_right], True, bgr3, 3, cv2.LINE_AA)
    elif kind == "pedestal":
        cv2.ellipse(canvas, (240, 340), (155, 44), 0, 0, 360, bgr1, -1, cv2.LINE_AA)
        cv2.rectangle(canvas, (85, 295), (395, 340), bgr1, -1)
        cv2.ellipse(canvas, (240, 295), (155, 44), 0, 0, 360, bgr3, -1, cv2.LINE_AA)
    elif kind == "device_frame":
        cv2.rectangle(canvas, (16, 16), (w - 16, h - 16), bgr1, 4)
        cv2.rectangle(canvas, (16, 16), (w - 16, 68), (38, 34, 30), -1)
        cv2.circle(canvas, (50, 42), 8, (68, 68, 239), -1, cv2.LINE_AA)
        cv2.circle(canvas, (76, 42), 8, (11, 158, 245), -1, cv2.LINE_AA)
        cv2.circle(canvas, (102, 42), 8, (129, 185, 16), -1, cv2.LINE_AA)
        cv2.rectangle(canvas, (44, 92), (w - 44, h - 44), bgr3, 2)
    elif kind == "bauhaus_monolith":
        cv2.rectangle(canvas, (30, 30), (230, 450), bgr3, 4)
        cv2.circle(canvas, (240, 240), 145, bgr1, -1, cv2.LINE_AA)
        cv2.rectangle(canvas, (240, 240), (420, 420), bgr3, -1)
    elif kind == "double_frame":
        cv2.rectangle(canvas, (18, 18), (w - 18, h - 18), bgr1, 5)
        cv2.rectangle(canvas, (36, 36), (w - 36, h - 36), bgr3, 2)
    elif kind == "corner_marks":
        m = 72
        for (px, py, dx, dy) in [(24, 24, 1, 1), (w - 24, 24, -1, 1), (24, h - 24, 1, -1), (w - 24, h - 24, -1, -1)]:
            cv2.line(canvas, (px + dx * m, py), (px, py), bgr1, 8, cv2.LINE_AA)
            cv2.line(canvas, (px, py), (px, py + dy * m), bgr1, 8, cv2.LINE_AA)
    elif kind in ("section_rule", "ruler_scale"):
        cv2.line(canvas, (24, h // 2), (w - 24, h // 2), bgr1, 5, cv2.LINE_AA)
        step = 28 if kind == "ruler_scale" else 48
        for x in range(32, w - 24, step):
            tick = 26 if (x // step) % 4 == 0 else 12
            cv2.line(canvas, (x, h // 2 - tick), (x, h // 2), bgr3, 2, cv2.LINE_AA)
    elif kind == "bracket_frame":
        cv2.polylines(canvas, [np.array([[110, 40], [40, 40], [40, h - 40], [110, h - 40]], dtype=np.int32)], False, bgr1, 10, cv2.LINE_AA)
        cv2.polylines(canvas, [np.array([[w - 110, 40], [w - 40, 40], [w - 40, h - 40], [w - 110, h - 40]], dtype=np.int32)], False, bgr3, 10, cv2.LINE_AA)
    elif kind == "halftone_dots":
        for y in range(36, h - 24, 44):
            for x in range(36, w - 24, 44):
                r = 3 + int(6 * ((x + y) / float(w + h)))
                cv2.circle(canvas, (x, y), r, bgr3, -1, cv2.LINE_AA)
    elif kind in ("iso_grid", "blueprint_mesh", "diagonal_hatch", "linen_grain"):
        step = 18 if kind == "linen_grain" else 40
        for i in range(-h, w + h, step):
            if kind == "diagonal_hatch":
                cv2.line(canvas, (i, 0), (i + h, h), bgr1, 10, cv2.LINE_AA)
            elif kind == "iso_grid":
                cv2.line(canvas, (i, 0), (i + int(h * 0.6), h), bgr1, 2, cv2.LINE_AA)
                cv2.line(canvas, (i + int(h * 0.6), 0), (i, h), bgr3, 2, cv2.LINE_AA)
            else:
                if 0 <= i < w:
                    cv2.line(canvas, (i, 0), (i, h), bgr1, 2)
                if 0 <= i < h:
                    cv2.line(canvas, (0, i), (w, i), bgr3, 1)
    elif kind.startswith("sticker_"):
        if kind == "sticker_pill":
            cv2.rectangle(canvas, (20, 28), (w - 20, h - 28), bgr1, 6)
        elif kind == "sticker_ribbon":
            cv2.rectangle(canvas, (30, 135), (w - 30, h - 135), bgr1, 6)
        else:
            cv2.circle(canvas, (w // 2, h // 2), int(min(w, h) * 0.40), bgr1, -1, cv2.LINE_AA)
            cv2.circle(canvas, (w // 2, h // 2), int(min(w, h) * 0.40), bgr3, 6, cv2.LINE_AA)
        label = el.get("badge_text") or el["title"]
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.95, 2)
        cv2.putText(canvas, label, (max(20, (w - tw) // 2), h // 2), cv2.FONT_HERSHEY_SIMPLEX, 0.95, bgr3, 2, cv2.LINE_AA)
        sub = el.get("subtitle_text") or ""
        if sub:
            (sw, _), _ = cv2.getTextSize(sub, cv2.FONT_HERSHEY_SIMPLEX, 0.52, 1)
            cv2.putText(canvas, sub, (max(20, (w - sw) // 2), h // 2 + 34), cv2.FONT_HERSHEY_SIMPLEX, 0.52, bgr3, 1, cv2.LINE_AA)
    elif kind in ("orbital_rings", "bauhaus_triad", "botanical_sprig", "sparkle_cluster"):
        if kind == "orbital_rings":
            for rad, col in [(180, bgr1), (132, bgr3), (84, bgr1), (36, bgr3)]:
                cv2.circle(canvas, (w // 2, h // 2), rad, col, 4, cv2.LINE_AA)
        elif kind == "bauhaus_triad":
            cv2.circle(canvas, (155, 175), 95, bgr1, -1, cv2.LINE_AA)
            cv2.rectangle(canvas, (195, 195), (385, 385), bgr3, -1)
            pts = np.array([[150, 390], [290, 140], [390, 390]], dtype=np.int32)
            cv2.polylines(canvas, [pts], True, bgr1, 5, cv2.LINE_AA)
        elif kind == "botanical_sprig":
            cv2.line(canvas, (240, 420), (240, 60), bgr1, 8, cv2.LINE_AA)
            for idx, y_p in enumerate([330, 260, 190, 125]):
                dir_x = 1 if idx % 2 == 0 else -1
                cv2.ellipse(canvas, (240 + dir_x * 65, y_p), (58, 24), dir_x * -28, 0, 360, bgr1 if idx % 2 == 0 else bgr3, -1, cv2.LINE_AA)
        else:
            for (sx, sy, sr) in [(240, 240, 72), (120, 130, 38), (360, 145, 42), (135, 355, 34), (355, 340, 48)]:
                pts = np.array([
                    [sx, sy - sr], [int(sx + sr * 0.26), int(sy - sr * 0.26)],
                    [sx + sr, sy], [int(sx + sr * 0.26), int(sy + sr * 0.26)],
                    [sx, sy + sr], [int(sx - sr * 0.26), int(sy + sr * 0.26)],
                    [sx - sr, sy], [int(sx - sr * 0.26), int(sy - sr * 0.26)],
                ], dtype=np.int32)
                cv2.fillPoly(canvas, [pts], bgr1)
    elif kind == "type_comp":
        cv2.rectangle(canvas, (8, 8), (w - 8, h - 8), bgr1, 3)
        cv2.rectangle(canvas, (28, 28), (118, 36), bgr1, -1)
        cv2.putText(canvas, str(el.get("badge_text") or el["title"])[:26], (28, int(h * 0.50)), cv2.FONT_HERSHEY_SIMPLEX, 1.05, bgr3, 2, cv2.LINE_AA)
        if el.get("subtitle_text"):
            cv2.putText(canvas, str(el["subtitle_text"])[:38], (28, int(h * 0.72)), cv2.FONT_HERSHEY_SIMPLEX, 0.62, bgr1, 1, cv2.LINE_AA)

    return canvas


def materialize_element_asset(
    element_id: str,
    target_dir: str | Path,
    fmt: str = "png",
) -> Path:
    """Write deterministic clean-room element asset (.svg or .png) into target_dir."""
    get_creative_element(element_id)
    out_dir = Path(target_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ext = "svg" if str(fmt).lower() == "svg" else "png"
    out_path = out_dir / f"{element_id}.{ext}"

    if ext == "svg":
        svg_text = build_element_svg(element_id)
        out_path.write_text(svg_text, encoding="utf-8")
        return out_path

    bgr = _render_element_bgr(element_id)
    ok, enc = cv2.imencode(".png", bgr, [cv2.IMWRITE_PNG_COMPRESSION, 6])
    if not ok:
        raise RuntimeError(f"Failed encoding creative element '{element_id}' to PNG")
    out_path.write_bytes(enc.tobytes())
    return out_path
