"""
Creator Engine — TypeVault Store-Scoped Facade (`engines.media.typevault`)
Delegates all catalog filtering, METADATA.pb parsing, security path/URL
validation, on-demand font downloads, license preservation, and manifest
generation to the canonical `engines.media.font_library` module so zero
typography logic is duplicated across the backend.
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path
from typing import Any, Dict, Optional

from engines.media.font_library import (
    build_compliance_manifest,
    download_font_files,
    list_catalog_fonts,
    load_font_catalog,
    load_preferences,
    lookup_font_from_github as lookup_font_catalog_entry,
    read_font_license,
    remove_cached_font,
    safe_font_path,
    save_preferences as save_font_preferences,
    summarize_installed,
)

_REPO_ROOT = Path(__file__).resolve().parents[2]


def _get_store_dir() -> Path:
    """Resolve isolated TypeVault storage directory, honoring env & test overrides."""
    env_dir = os.getenv("TYPEVAULT_STORE_DIR", "").strip()
    if env_dir:
        root = Path(env_dir)
    else:
        try:
            from app.config.settings import settings

            root = Path(settings.MEDIA_STORAGE_ROOT) / "typevault"
        except Exception:
            root = _REPO_ROOT / "storage" / "typevault"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _fonts_dir() -> Path:
    d = _get_store_dir() / "fonts"
    d.mkdir(parents=True, exist_ok=True)
    return d


def load_catalog() -> Dict[str, Any]:
    return load_font_catalog()


def list_fonts(
    category: Optional[str] = None,
    script: Optional[str] = None,
    license_name: Optional[str] = None,
    q: Optional[str] = None,
) -> Dict[str, Any]:
    return list_catalog_fonts(
        category=category or "all",
        script=script or "all",
        license_code=license_name or "all",
        query=q or "",
    )


def list_installed_summary() -> Dict[str, Any]:
    return summarize_installed(_fonts_dir())


async def download_font(payload: Dict[str, Any]) -> Dict[str, Any]:
    return await asyncio.to_thread(download_font_files, _fonts_dir(), payload)


def remove_font(slug: str, filename: Optional[str] = None) -> Dict[str, Any]:
    try:
        summary = remove_cached_font(_fonts_dir(), slug, filename=filename)
    except FileNotFoundError:
        summary = summarize_installed(_fonts_dir())
    return {"ok": True, "summary": summary}


def resolve_cached_font_file(license_dir: str, slug: str, filename: str) -> Path:
    target = safe_font_path(_fonts_dir(), license_dir, slug, filename)
    if not target.is_file():
        raise FileNotFoundError("Cached font file not found.")
    return target


async def get_font_license(
    slug: str,
    license_dir: Optional[str] = None,
    license_file: Optional[str] = None,
) -> Dict[str, Any]:
    return await asyncio.to_thread(
        read_font_license,
        _fonts_dir(),
        slug,
        license_dir=license_dir,
        license_file=license_file,
    )


async def lookup_font_from_github(query: str) -> Dict[str, Any]:
    font = await asyncio.to_thread(lookup_font_catalog_entry, query)
    if not font:
        raise FileNotFoundError(f"Font family '{query}' not found in google/fonts (ofl/apache/ufl).")
    return {"ok": True, "font": font}


def export_font_manifest() -> Dict[str, Any]:
    return build_compliance_manifest(_fonts_dir())


def get_preferences() -> Dict[str, Any]:
    return load_preferences(_get_store_dir())


def save_preferences(prefs: Dict[str, Any]) -> Dict[str, Any]:
    clean = save_font_preferences(
        _get_store_dir(),
        favorites=list(prefs.get("favorites") or []),
        custom_fonts=list(prefs.get("customFonts") or []),
    )
    return {"ok": True, "prefs": clean}


FONT_PAIRING_PRESETS: List[Dict[str, Any]] = [
    {
        "id": "pair_luxury_editorial",
        "name": "Atelier Editorial Serif + Humanist",
        "industry": "Luxury & Fashion",
        "mood": "Editorial Couture",
        "headingSlug": "playfairdisplay",
        "headingFamily": "Playfair Display",
        "bodySlug": "dmsans",
        "bodyFamily": "DM Sans",
        "captionSlug": "ibmplexmono",
        "captionFamily": "IBM Plex Mono",
        "sampleHeadline": "Quiet Form & Tactile Permanence",
        "sampleBody": "Refined serif contrast paired with clean geometric prose.",
    },
    {
        "id": "pair_tech_engineering",
        "name": "Systems Mono + Geometric Sans",
        "industry": "Technology & SaaS",
        "mood": "Technical Precision",
        "headingSlug": "spacegrotesk",
        "headingFamily": "Space Grotesk",
        "bodySlug": "inter",
        "bodyFamily": "Inter",
        "captionSlug": "jetbrainsmono",
        "captionFamily": "JetBrains Mono",
        "sampleHeadline": "Deterministic Cloud Production",
        "sampleBody": "Crisp tabular clarity for product dashboards and technical docs.",
    },
    {
        "id": "pair_architecture_swiss",
        "name": "Swiss Modernist Grotesk",
        "industry": "Architecture & Real estate",
        "mood": "Structural Clarity",
        "headingSlug": "bricolagegrotesque",
        "headingFamily": "Bricolage Grotesque",
        "bodySlug": "plusjakartasans",
        "bodyFamily": "Plus Jakarta Sans",
        "captionSlug": "spacemono",
        "captionFamily": "Space Mono",
        "sampleHeadline": "Daylight Timber & Civic Scale",
        "sampleBody": "Expressive structural display anchored by neutral grid copy.",
    },
    {
        "id": "pair_ecommerce_commerce",
        "name": "Kinetic Display + Conversion Sans",
        "industry": "E-Commerce & Fitness",
        "mood": "High Velocity",
        "headingSlug": "bebasneue",
        "headingFamily": "Bebas Neue",
        "bodySlug": "outfit",
        "bodyFamily": "Outfit",
        "captionSlug": "robotomono",
        "captionFamily": "Roboto Mono",
        "sampleHeadline": "SEASONAL ARCHIVE DROP",
        "sampleBody": "Condensed impact headers driving immediate product scanability.",
    },
    {
        "id": "pair_healthcare_clinical",
        "name": "Clinical Authority Serif + Sans",
        "industry": "Healthcare & Education",
        "mood": "Trustworthy & Warm",
        "headingSlug": "sourceserif4",
        "headingFamily": "Source Serif 4",
        "bodySlug": "worksans",
        "bodyFamily": "Work Sans",
        "captionSlug": "ibmplexmono",
        "captionFamily": "IBM Plex Mono",
        "sampleHeadline": "Evidence-First Patient Care",
        "sampleBody": "High x-height open counters engineered for effortless clinical reading.",
    },
    {
        "id": "pair_gaming_kinetic",
        "name": "Cyber Arcade + High-Contrast UI",
        "industry": "Gaming",
        "mood": "Electric Energy",
        "headingSlug": "unbounded",
        "headingFamily": "Unbounded",
        "bodySlug": "manrope",
        "bodyFamily": "Manrope",
        "captionSlug": "firacode",
        "captionFamily": "Fira Code",
        "sampleHeadline": "TOURNAMENT SERIES FINALS",
        "sampleBody": "Wide geometric silhouette built for overlays, thumbnails & HUDs.",
    },
    {
        "id": "pair_food_hospitality",
        "name": "Culinary Soft Serif + Warm Sans",
        "industry": "Food and beverages",
        "mood": "Artisanal Harvest",
        "headingSlug": "fraunces",
        "headingFamily": "Fraunces",
        "bodySlug": "lato",
        "bodyFamily": "Lato",
        "captionSlug": "caveat",
        "captionFamily": "Caveat",
        "sampleHeadline": "Single-Origin Autumn Harvest",
        "sampleBody": "Optical soft serifs paired with handwritten menu tasting accents.",
    },
    {
        "id": "pair_travel_monograph",
        "name": "High-Contrast Roman + Clean Sans",
        "industry": "Travel",
        "mood": "Destination Feature",
        "headingSlug": "cinzel",
        "headingFamily": "Cinzel",
        "bodySlug": "opensans",
        "bodyFamily": "Open Sans",
        "captionSlug": "crimsonpro",
        "captionFamily": "Crimson Pro",
        "sampleHeadline": "Coastal Horizons & Stone Villas",
        "sampleBody": "Classical engraved proportion for boutique resort storytelling.",
    },
    {
        "id": "pair_arabic_rtl_modern",
        "name": "Arabic Editorial RTL + Bilingual Sans",
        "industry": "Multilingual / RTL",
        "mood": "Bilingual Modernist",
        "headingSlug": "cairo",
        "headingFamily": "Cairo",
        "bodySlug": "ibmplexsansarabic",
        "bodyFamily": "IBM Plex Sans Arabic",
        "captionSlug": "tajawal",
        "captionFamily": "Tajawal",
        "direction": "rtl",
        "sampleHeadline": "تصميم أنظمة الهوية البصرية",
        "sampleBody": "نصوص عربية واضحة وموزونة متوافقة مع التخطيط من اليمين إلى اليسار.",
    },
    {
        "id": "pair_arabic_classical_naskh",
        "name": "Amiri Literary RTL + Noto Sans",
        "industry": "Multilingual / Publishing",
        "mood": "Literary Heritage",
        "headingSlug": "amiri",
        "headingFamily": "Amiri",
        "bodySlug": "notosansarabic",
        "bodyFamily": "Noto Sans Arabic",
        "captionSlug": "cairo",
        "captionFamily": "Cairo",
        "direction": "rtl",
        "sampleHeadline": "مختارات من الفنون المعمارية",
        "sampleBody": "خط نسخ كلاسيكي متناغم للعناوين الثقافية والمجلات.",
    },
    {
        "id": "pair_personal_brand_script",
        "name": "Founder Monograph + Signature Script",
        "industry": "Personal branding",
        "mood": "Signature & Authentic",
        "headingSlug": "dmserifdisplay",
        "headingFamily": "DM Serif Display",
        "bodySlug": "figtree",
        "bodyFamily": "Figtree",
        "captionSlug": "sacramento",
        "captionFamily": "Sacramento",
        "sampleHeadline": "Craftsmanship Beyond Metrics",
        "sampleBody": "Personal portfolio editorial lockup with signature flourishe script.",
    },
    {
        "id": "pair_cjk_global_launch",
        "name": "Global CJK + Latin Launch Stack",
        "industry": "Global Commerce",
        "mood": "Multilingual Clean",
        "headingSlug": "syne",
        "headingFamily": "Syne",
        "bodySlug": "notosansjp",
        "bodyFamily": "Noto Sans JP",
        "captionSlug": "notosanskr",
        "captionFamily": "Noto Sans KR",
        "sampleHeadline": "Global Campaign Edition 2026",
        "sampleBody": "東京・ソウル・チューリッヒを繋ぐデザインシステム。",
    },
]


EDITORIAL_TYPE_LAYOUTS: List[Dict[str, Any]] = [
    {
        "id": "typlay_editorial_feature",
        "name": "Magazine Cover Hierarchy",
        "description": "Kicker tracking, high-contrast serif headline, and balanced two-line deck.",
        "pairingId": "pair_luxury_editorial",
        "direction": "ltr",
        "layers": [
            {"type": "text", "role": "kicker", "dx": 0, "dy": 0, "width": 720, "height": 34, "style": {"fontFamily": "IBM Plex Mono", "fontSize": 16, "fontWeight": "600", "letterSpacing": 2.2, "fill": "#D4AF37", "textTransform": "uppercase"}, "content": {"text": "AUTUMN MONOGRAPH / VOL. 12"}},
            {"type": "text", "role": "headline", "dx": 0, "dy": 42, "width": 720, "height": 150, "style": {"fontFamily": "Playfair Display", "fontSize": 62, "fontWeight": "700", "lineHeight": 1.08, "fill": "#FAF8F4"}, "content": {"text": "Architecture Built For Quiet Permanence"}},
            {"type": "text", "role": "subtext", "dx": 0, "dy": 204, "width": 660, "height": 72, "style": {"fontFamily": "DM Sans", "fontSize": 22, "fontWeight": "400", "lineHeight": 1.4, "fill": "#D6D3CD"}, "content": {"text": "Tactile stone facades shaped around natural seasonal light."}},
        ],
    },
    {
        "id": "typlay_metric_callout",
        "name": "Data Impact Split Stack",
        "description": "Oversized numeric KPI stacked cleanly over analytical context.",
        "pairingId": "pair_tech_engineering",
        "direction": "ltr",
        "layers": [
            {"type": "text", "role": "headline", "dx": 0, "dy": 0, "width": 520, "height": 110, "style": {"fontFamily": "Space Grotesk", "fontSize": 92, "fontWeight": "700", "lineHeight": 1.0, "fill": "#00C8E8"}, "content": {"text": "94.6%"}},
            {"type": "text", "role": "kicker", "dx": 0, "dy": 114, "width": 520, "height": 36, "style": {"fontFamily": "JetBrains Mono", "fontSize": 18, "fontWeight": "700", "letterSpacing": 1.6, "fill": "#F8FAFC"}, "content": {"text": "FIRST-PASS BRAND COMPLIANCE"}},
            {"type": "text", "role": "subtext", "dx": 0, "dy": 156, "width": 520, "height": 68, "style": {"fontFamily": "Inter", "fontSize": 20, "fontWeight": "400", "lineHeight": 1.38, "fill": "#94A3B8"}, "content": {"text": "Verified automatically across 14 studio export targets."}},
        ],
    },
    {
        "id": "typlay_rtl_arabic_hero",
        "name": "Arabic Editorial RTL Lockup",
        "description": "Right-to-left native Arabic typographic composition with Cairo & IBM Plex Sans Arabic.",
        "pairingId": "pair_arabic_rtl_modern",
        "direction": "rtl",
        "layers": [
            {"type": "text", "role": "kicker", "dx": 0, "dy": 0, "width": 720, "height": 38, "style": {"fontFamily": "Tajawal", "fontSize": 20, "fontWeight": "700", "fill": "#00C8E8", "textDirection": "rtl", "align": "right"}, "content": {"text": "استوديو التصميم المعماري"}},
            {"type": "text", "role": "headline", "dx": 0, "dy": 48, "width": 720, "height": 145, "style": {"fontFamily": "Cairo", "fontSize": 60, "fontWeight": "700", "lineHeight": 1.2, "fill": "#FAF8F4", "textDirection": "rtl", "align": "right"}, "content": {"text": "تجربة بصرية متكاملة للهوية الرقمية"}},
            {"type": "text", "role": "subtext", "dx": 0, "dy": 205, "width": 720, "height": 74, "style": {"fontFamily": "IBM Plex Sans Arabic", "fontSize": 24, "fontWeight": "400", "lineHeight": 1.45, "fill": "#D6D3CD", "textDirection": "rtl", "align": "right"}, "content": {"text": "قوالب عربية قابلة للتعديل بدقة طباعية عالية ودعم كامل للاتجاه."}},
        ],
    },
    {
        "id": "typlay_variable_specimen",
        "name": "Variable Weight Axes Specimen",
        "description": "Showcases Fraunces variable axes (opsz/wght/SOFT) for tactile posters.",
        "pairingId": "pair_food_hospitality",
        "direction": "ltr",
        "layers": [
            {"type": "text", "role": "headline", "dx": 0, "dy": 0, "width": 680, "height": 140, "style": {"fontFamily": "Fraunces", "fontSize": 72, "fontWeight": "700", "fontVariationSettings": "\"wght\" 750, \"opsz\" 96, \"SOFT\" 80", "lineHeight": 1.06, "fill": "#FDE68A"}, "content": {"text": "Botanical Tasting"}},
            {"type": "text", "role": "subtext", "dx": 0, "dy": 148, "width": 640, "height": 64, "style": {"fontFamily": "Lato", "fontSize": 22, "fontWeight": "400", "lineHeight": 1.4, "fill": "#E2E8F0"}, "content": {"text": "Fine-tune weight, optical size & softness directly in Typography controls."}},
        ],
    },
    {
        "id": "typlay_promo_banner_stack",
        "name": "High-Impact Retail Offer Stack",
        "description": "All-caps condensed display lockup for product ads & e-commerce cards.",
        "pairingId": "pair_ecommerce_commerce",
        "direction": "ltr",
        "layers": [
            {"type": "text", "role": "kicker", "dx": 0, "dy": 0, "width": 560, "height": 34, "style": {"fontFamily": "Roboto Mono", "fontSize": 18, "fontWeight": "700", "letterSpacing": 2.0, "fill": "#60A5FA", "textTransform": "uppercase"}, "content": {"text": "LIMITED 48-HOUR ARCHIVE"}},
            {"type": "text", "role": "headline", "dx": 0, "dy": 42, "width": 620, "height": 120, "style": {"fontFamily": "Bebas Neue", "fontSize": 84, "fontWeight": "700", "lineHeight": 1.0, "fill": "#FFFFFF"}, "content": {"text": "SAVE 25% SITEWIDE"}},
            {"type": "text", "role": "subtext", "dx": 0, "dy": 168, "width": 580, "height": 54, "style": {"fontFamily": "Outfit", "fontSize": 22, "fontWeight": "500", "fill": "#CBD5E1"}, "content": {"text": "Complimentary courier dispatch with verified tracking."}},
        ],
    },
    {
        "id": "typlay_quote_citation",
        "name": "Editorial Pull-Quote & Attribution",
        "description": "Italic high-contrast quotation paired with compact small-caps credit.",
        "pairingId": "pair_personal_brand_script",
        "direction": "ltr",
        "layers": [
            {"type": "text", "role": "headline", "dx": 0, "dy": 0, "width": 680, "height": 130, "style": {"fontFamily": "DM Serif Display", "fontSize": 44, "fontStyle": "italic", "lineHeight": 1.22, "fill": "#FAF8F4"}, "content": {"text": "\"Great design systems liberate teams to take bolder creative risks.\""}},
            {"type": "text", "role": "disclaimer", "dx": 0, "dy": 146, "width": 680, "height": 42, "style": {"fontFamily": "Figtree", "fontSize": 20, "fontWeight": "600", "letterSpacing": 1.2, "fill": "#A1A1AA"}, "content": {"text": "OMAR AL-HADID  -  CHIEF CREATIVE OFFICER"}},
        ],
    },
]
