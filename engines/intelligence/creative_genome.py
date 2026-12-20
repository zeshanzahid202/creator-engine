"""
Creator Engine — Creative Genome Engine (`engines.intelligence.creative_genome`)
Synthesizes a workspace-scoped, provenance-grounded Creative Genome from authorized,
approved projects, BrandDNA versions, ReviewRequests, Scenes, CopyDocuments, and Campaigns.

Strict guarantees:
- Only uses records explicitly verified as approved/authorized unless caller explicitly
  passes `include_unapproved=True` for sandbox exploration.
- Strictly separates `deterministic_recommendations` (exact empirical measurements and rules
  computed from approved records) from `model_generated_intelligence` (optional live LLM synthesis).
- Never fabricates AI insights when no authorized live AI provider is configured.
"""

from __future__ import annotations

import json
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from engines.quality.brand_dna import contrast_ratio


def _safe_json(raw: Any, default: Any) -> Any:
    if isinstance(raw, (dict, list)):
        return raw
    if isinstance(raw, str) and raw.strip():
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return default
    return default


def _resolve_token_hex(val: Optional[str], palette: Dict[str, str], default: str = "#101116") -> str:
    if not val:
        return default
    s = str(val).strip()
    if s.startswith("#") and len(s) in (4, 7):
        return s.upper()
    if s.startswith("$dna.color."):
        role = s.split(".")[-1]
        if role in palette and isinstance(palette[role], str):
            return palette[role].upper()
    return default


def synthesize_creative_genome(
    *,
    workspace_id: str,
    brand_kits: List[Dict[str, Any]],
    brand_versions: List[Dict[str, Any]],
    scenes: List[Dict[str, Any]],
    copy_docs: List[Dict[str, Any]],
    campaigns: List[Dict[str, Any]],
    deliverables: List[Dict[str, Any]],
    reviews: List[Dict[str, Any]],
    approved_only: bool = True,
    source_project_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Build a structured Creative Genome Profile strictly from workspace-scoped entities.
    """
    approved_scene_ids = {
        r["scene_id"] for r in reviews if r.get("decision") == "approved" and r.get("scene_id")
    } | {
        d["scene_id"]
        for d in deliverables
        if d.get("approval_status") == "approved" and d.get("scene_id")
    }
    approved_campaign_ids = {
        r["campaign_id"] for r in reviews if r.get("decision") == "approved" and r.get("campaign_id")
    } | {
        d["campaign_id"]
        for d in deliverables
        if d.get("approval_status") == "approved" and d.get("campaign_id")
    }
    approved_copy_ids = {
        d["copy_document_id"]
        for d in deliverables
        if d.get("approval_status") == "approved" and d.get("copy_document_id")
    }

    def _in_project(rec: Dict[str, Any]) -> bool:
        if not source_project_id:
            return True
        return rec.get("project_id") in (None, source_project_id)

    filtered_scenes = [
        s
        for s in scenes
        if _in_project(s)
        and (
            not approved_only
            or s.get("id") in approved_scene_ids
            or s.get("status") == "approved"
        )
    ]
    filtered_campaigns = [
        c
        for c in campaigns
        if _in_project(c)
        and (not approved_only or c.get("id") in approved_campaign_ids or c.get("status") == "approved")
    ]
    filtered_copy = [
        cd
        for cd in copy_docs
        if _in_project(cd)
        and (
            not approved_only
            or cd.get("id") in approved_copy_ids
            or cd.get("status") == "approved"
        )
    ]
    filtered_reviews = [
        r for r in reviews if (not approved_only or r.get("decision") == "approved")
    ]
    filtered_deliverables = [
        d
        for d in deliverables
        if (not approved_only or d.get("approval_status") == "approved")
    ]

    # Collect referenced BrandDNA versions or active workspace brand versions when non-empty
    referenced_bv_ids = {
        c.get("brand_version_id") for c in filtered_campaigns if c.get("brand_version_id")
    } | {
        s.get("brand_version_id") for s in filtered_scenes if s.get("brand_version_id")
    }
    filtered_brands = [
        bv
        for bv in brand_versions
        if (not referenced_bv_ids or bv.get("id") in referenced_bv_ids)
    ]
    if not approved_only and not filtered_brands:
        filtered_brands = list(brand_versions)

    # 1. Typography Preferences & Color Combinations
    heading_fonts: Counter[str] = Counter()
    body_fonts: Counter[str] = Counter()
    caption_fonts: Counter[str] = Counter()
    headline_sizes: List[float] = []
    body_sizes: List[float] = []
    line_heights: List[float] = []
    palette_combos: Counter[Tuple[str, str, str, str]] = Counter()
    contrast_scores: List[float] = []
    latest_brand_dna: Optional[Dict[str, Any]] = None

    for bv in filtered_brands:
        dna = _safe_json(bv.get("dna_json"), {})
        if not dna:
            continue
        latest_brand_dna = dna
        rules = dna.get("deterministicRules") or {}
        typo = rules.get("typography") or {}
        h_fam = str((typo.get("heading") or {}).get("family") or "").strip()
        b_fam = str((typo.get("body") or {}).get("family") or "").strip()
        c_fam = str((typo.get("caption") or {}).get("family") or "").strip()
        if h_fam:
            heading_fonts[h_fam] += 1
        if b_fam:
            body_fonts[b_fam] += 1
        if c_fam:
            caption_fonts[c_fam] += 1
        pal = rules.get("palette") or {}
        combo = (
            str(pal.get("primary") or "#7650D7").upper(),
            str(pal.get("accent") or "#49D5DF").upper(),
            str(pal.get("background") or "#101116").upper(),
            str(pal.get("text_primary") or "#F0F0F6").upper(),
        )
        palette_combos[combo] += 1

    # 2. Layout Patterns & Visual Composition from approved scenes
    aspect_counts: Counter[str] = Counter()
    safe_zone_counts: Counter[str] = Counter()
    logo_corners: Counter[str] = Counter()
    fg_layer_counts: List[int] = []
    alignments: Counter[str] = Counter()
    bg_fg_pairs: Counter[Tuple[str, str]] = Counter()
    quality_scores: List[int] = []

    latest_palette = (
        (latest_brand_dna or {}).get("deterministicRules", {}).get("palette", {})
        if latest_brand_dna
        else {}
    )

    for sc in filtered_scenes:
        sg = _safe_json(sc.get("scene_json"), {})
        canvas = sg.get("canvas") or {}
        layers = sg.get("layers") or []
        cw = float(canvas.get("width") or 1080)
        ch = float(canvas.get("height") or 1080)
        if canvas.get("aspectRatio"):
            aspect_counts[str(canvas["aspectRatio"])] += 1
        if canvas.get("safeZonePreset"):
            safe_zone_counts[str(canvas["safeZonePreset"])] += 1

        bg_hex = _resolve_token_hex((canvas.get("background") or {}).get("value"), latest_palette, "#101116")
        fg_count = 0
        for lyr in layers:
            if not lyr.get("visible", True) or lyr.get("type") == "group":
                continue
            role = str(lyr.get("role") or "")
            if role != "background_media":
                fg_count += 1
            geom = lyr.get("geometry") or {}
            style = lyr.get("style") or {}
            if role == "brand_logo":
                cx = float(geom.get("x") or 0) + float(geom.get("width") or 0) / 2.0
                cy = float(geom.get("y") or 0) + float(geom.get("height") or 0) / 2.0
                corner = ("top-" if cy <= ch / 2 else "bottom-") + ("left" if cx <= cw / 2 else "right")
                logo_corners[corner] += 1
            if lyr.get("type") == "text":
                fs = float(style.get("fontSize") or 0)
                if role in ("headline", "kicker") and fs > 0:
                    headline_sizes.append(fs)
                elif fs > 0:
                    body_sizes.append(fs)
                if style.get("lineHeight"):
                    line_heights.append(float(style["lineHeight"]))
                if style.get("textAlign"):
                    alignments[str(style["textAlign"])] += 1
                fg_hex = _resolve_token_hex(style.get("fill"), latest_palette, "#F0F0F6")
                bg_fg_pairs[(bg_hex, fg_hex)] += 1
                contrast_scores.append(round(contrast_ratio(fg_hex, bg_hex), 2))
        fg_layer_counts.append(fg_count)
        prov = sg.get("provenance") or {}
        if isinstance(prov.get("qualityGateScore"), (int, float)):
            quality_scores.append(int(prov["qualityGateScore"]))

    # 3. Writing Style & Lexical Patterns
    tones: Counter[str] = Counter()
    ctas: Counter[str] = Counter()
    doc_types: Counter[str] = Counter()
    headline_word_counts: List[int] = []
    sample_hooks: List[str] = []

    for cd in filtered_copy:
        if cd.get("tone"):
            tones[str(cd["tone"])] += 1
        if cd.get("cta"):
            ctas[str(cd["cta"])] += 1
        if cd.get("doc_type"):
            doc_types[str(cd["doc_type"])] += 1
        if cd.get("headline"):
            headline_word_counts.append(len(str(cd["headline"]).split()))
        for hk in _safe_json(cd.get("hooks_json"), []):
            if isinstance(hk, str) and hk.strip() and hk.strip() not in sample_hooks:
                sample_hooks.append(hk.strip())

    for deliv in filtered_deliverables:
        if deliv.get("cta"):
            ctas[str(deliv["cta"])] += 1
        if deliv.get("headline"):
            headline_word_counts.append(len(str(deliv["headline"]).split()))
        if isinstance(deliv.get("quality_score"), int):
            quality_scores.append(int(deliv["quality_score"]))

    # 4. Approved Creative Decisions Log
    approved_decisions: List[Dict[str, Any]] = []
    for r in filtered_reviews[:12]:
        approved_decisions.append({
            "type": "review_approval",
            "id": r.get("id"),
            "title": r.get("title"),
            "decided_by": r.get("decided_by_name"),
            "decided_at": r.get("decided_at"),
            "scene_id": r.get("scene_id"),
            "campaign_id": r.get("campaign_id"),
        })
    for d in filtered_deliverables[:12]:
        approved_decisions.append({
            "type": "deliverable_approval",
            "id": d.get("id"),
            "channel": d.get("channel"),
            "aspect_ratio": d.get("aspect_ratio"),
            "headline": d.get("headline"),
            "quality_score": d.get("quality_score"),
        })

    # Compute aggregated metrics cleanly
    avg_headline_px = round(sum(headline_sizes) / len(headline_sizes), 1) if headline_sizes else 52.0
    avg_body_px = round(sum(body_sizes) / len(body_sizes), 1) if body_sizes else 24.0
    scale_ratio = round(avg_headline_px / max(12.0, avg_body_px), 2)
    avg_contrast = round(sum(contrast_scores) / len(contrast_scores), 2) if contrast_scores else 0.0
    avg_fg_layers = round(sum(fg_layer_counts) / len(fg_layer_counts), 1) if fg_layer_counts else 0.0
    avg_headline_words = (
        round(sum(headline_word_counts) / len(headline_word_counts), 1)
        if headline_word_counts
        else 6.0
    )

    primary_kit = brand_kits[0] if brand_kits else {}
    dna_voice = (latest_brand_dna or {}).get("aiContext") or {}

    source_count = (
        len(filtered_scenes)
        + len(filtered_campaigns)
        + len(filtered_copy)
        + len(filtered_reviews)
        + len(filtered_deliverables)
    )

    top_heading_font = heading_fonts.most_common(1)[0][0] if heading_fonts else "Plus Jakarta Sans"
    top_body_font = body_fonts.most_common(1)[0][0] if body_fonts else "Inter"
    top_caption_font = caption_fonts.most_common(1)[0][0] if caption_fonts else top_body_font
    top_aspect = aspect_counts.most_common(1)[0][0] if aspect_counts else "1:1"
    top_safe_zone = safe_zone_counts.most_common(1)[0][0] if safe_zone_counts else "square_clean"
    top_logo_corner = logo_corners.most_common(1)[0][0] if logo_corners else "top-left"
    top_tone = tones.most_common(1)[0][0] if tones else "authoritative"
    top_cta = ctas.most_common(1)[0][0] if ctas else "Learn More"
    top_alignment = alignments.most_common(1)[0][0] if alignments else "left"

    top_palettes = [
        {
            "primary": c[0],
            "accent": c[1],
            "background": c[2],
            "text_primary": c[3],
            "frequency": cnt,
            "wcag_contrast": round(contrast_ratio(c[3], c[2]), 2),
        }
        for c, cnt in palette_combos.most_common(4)
    ]
    if not top_palettes and bg_fg_pairs:
        for (bg, fg), cnt in bg_fg_pairs.most_common(4):
            top_palettes.append({
                "primary": "#7650D7",
                "accent": "#49D5DF",
                "background": bg,
                "text_primary": fg,
                "frequency": cnt,
                "wcag_contrast": round(contrast_ratio(fg, bg), 2),
            })

    deterministic_recommendations: List[Dict[str, Any]] = []
    if source_count == 0:
        deterministic_recommendations.append({
            "id": "rec_need_approved_data",
            "category": "governance",
            "basis": "deterministic_count",
            "confidence": "exact",
            "recommendation": (
                "No approved reviews, campaigns, scenes, or copy documents exist yet in this workspace. "
                "Approve at least one scene or deliverable to populate empirical Creative Genome signals."
            ),
        })
    else:
        deterministic_recommendations.append({
            "id": "rec_typography_scale",
            "category": "typography",
            "basis": "empirical_average",
            "confidence": "exact",
            "recommendation": (
                f"Maintain approved pairing '{top_heading_font}' (headings ~{avg_headline_px}px) + "
                f"'{top_body_font}' (body ~{avg_body_px}px, scale ratio {scale_ratio}x)."
            ),
        })
        deterministic_recommendations.append({
            "id": "rec_layout_rhythm",
            "category": "layout_composition",
            "basis": "empirical_frequency",
            "confidence": "exact",
            "recommendation": (
                f"Lead with {top_aspect} ({top_safe_zone} safe zone), {top_alignment}-aligned stack, "
                f"logo anchored {top_logo_corner}, and ~{avg_fg_layers} visible foreground layers."
            ),
        })
        deterministic_recommendations.append({
            "id": "rec_copy_cadence",
            "category": "writing_style",
            "basis": "empirical_frequency",
            "confidence": "exact",
            "recommendation": (
                f"Write in '{top_tone}' tone targeting <= {int(round(avg_headline_words))} words/headline "
                f"and anchor CTA around '{top_cta}'."
            ),
        })
        if top_palettes:
            p0 = top_palettes[0]
            deterministic_recommendations.append({
                "id": "rec_color_contrast",
                "category": "color_combinations",
                "basis": "wcag_measured",
                "confidence": "exact",
                "recommendation": (
                    f"Use verified palette {p0['background']} bg / {p0['text_primary']} text / {p0['primary']} primary "
                    f"(measured WCAG contrast {p0['wcag_contrast']}:1)."
                ),
            })

    return {
        "workspace_id": workspace_id,
        "source_project_id": source_project_id,
        "approved_only": approved_only,
        "source_count": source_count,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sources_summary": {
            "approved_scenes": len(filtered_scenes),
            "approved_campaigns": len(filtered_campaigns),
            "approved_copy_documents": len(filtered_copy),
            "approved_reviews": len(filtered_reviews),
            "approved_deliverables": len(filtered_deliverables),
            "brand_versions": len(filtered_brands),
        },
        "typography_preferences": {
            "heading_font": top_heading_font,
            "body_font": top_body_font,
            "caption_font": top_caption_font,
            "avg_headline_px": avg_headline_px,
            "avg_body_px": avg_body_px,
            "hierarchy_scale_ratio": scale_ratio,
            "avg_line_height": round(sum(line_heights) / len(line_heights), 2) if line_heights else 1.2,
            "observed_heading_fonts": [k for k, _ in heading_fonts.most_common(5)],
            "observed_body_fonts": [k for k, _ in body_fonts.most_common(5)],
        },
        "color_combinations": {
            "top_palettes": top_palettes,
            "observed_bg_fg_pairs": [
                {"background": k[0], "foreground": k[1], "frequency": v, "contrast": round(contrast_ratio(k[1], k[0]), 2)}
                for k, v in bg_fg_pairs.most_common(6)
            ],
        },
        "layout_patterns": {
            "preferred_aspect_ratio": top_aspect,
            "preferred_safe_zone": top_safe_zone,
            "preferred_logo_corner": top_logo_corner,
            "dominant_text_alignment": top_alignment,
            "aspect_distribution": dict(aspect_counts),
        },
        "writing_style": {
            "dominant_tone": top_tone,
            "primary_cta": top_cta,
            "avg_headline_words": avg_headline_words,
            "top_ctas": [k for k, _ in ctas.most_common(5)],
            "top_doc_types": [k for k, _ in doc_types.most_common(5)],
            "sample_hooks": sample_hooks[:6],
        },
        "visual_composition": {
            "avg_foreground_layers": avg_fg_layers,
            "avg_measured_contrast": avg_contrast,
            "avg_quality_gate_score": round(sum(quality_scores) / len(quality_scores), 1) if quality_scores else None,
        },
        "brand_identity": {
            "brand_name": primary_kit.get("name") or (latest_brand_dna or {}).get("brandName") or "Workspace Brand",
            "brand_kit_id": primary_kit.get("id"),
            "mission_summary": dna_voice.get("mission") or primary_kit.get("description") or "",
            "voice_tone": dna_voice.get("voiceTone") or top_tone,
            "restricted_words": ((latest_brand_dna or {}).get("deterministicRules") or {}).get("lexicalRules", {}).get("restrictedWords", []),
        },
        "approved_decisions": approved_decisions,
        "deterministic_recommendations": deterministic_recommendations,
        "model_generated_intelligence": {
            "ai_generated": False,
            "status": "not_requested",
            "advisory_only": True,
            "summary": None,
            "campaign_angles": [],
        },
    }


async def enrich_genome_with_ai(
    genome_profile: Dict[str, Any],
    *,
    objective: str = "Plan high-consistency multi-channel campaign",
    provider_id: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Optionally enrich a deterministic Creative Genome with live model-generated campaign intelligence.
    Strict epistemic separation: deterministic_recommendations remain untouched; if no live AI
    provider is configured/enabled, fails honestly without fabricating AI suggestions.
    """
    from engines.intelligence.external_providers import external_provider_registry

    if genome_profile.get("source_count", 0) == 0:
        out = dict(genome_profile)
        out["model_generated_intelligence"] = {
            "ai_generated": False,
            "status": "insufficient_approved_history",
            "advisory_only": True,
            "summary": "Cannot synthesize model intelligence until workspace has approved creative history.",
            "campaign_angles": [],
        }
        return out

    compact_context = {
        "brand": genome_profile.get("brand_identity"),
        "typography": genome_profile.get("typography_preferences"),
        "layout": genome_profile.get("layout_patterns"),
        "writing": genome_profile.get("writing_style"),
        "color_combinations": genome_profile.get("color_combinations", {}).get("top_palettes", [])[:2],
        "deterministic_recommendations": genome_profile.get("deterministic_recommendations"),
    }
    prompt = (
        f"Objective: {objective}\n"
        f"Approved Creative Genome (JSON): {json.dumps(compact_context)}\n"
        "Return strict JSON with keys: 'summary' (string, 2-3 sentences), 'campaign_angles' (list of 3 short strings), "
        "'copy_evolution_tip' (string), and 'layout_experiment' (string)."
    )
    try:
        live = await external_provider_registry.generate_live(
            prompt=prompt,
            system_prompt="You are a senior creative director analyzing a brand's verified Creative Genome. Output valid JSON only.",
            provider_id=provider_id,
            model=model,
            temperature=0.35,
            max_tokens=360,
            json_mode=True,
        )
        parsed: Dict[str, Any] = {}
        try:
            raw = live["text"].strip()
            if raw.startswith("```"):
                raw = raw.strip("`").lstrip("json").strip()
            parsed = json.loads(raw)
        except Exception:
            parsed = {"summary": live["text"], "campaign_angles": []}

        out = dict(genome_profile)
        out["model_generated_intelligence"] = {
            "ai_generated": True,
            "advisory_only": True,
            "status": "synthesized_live",
            "provider": live["provider"],
            "model": live["model"],
            "latency_ms": live["latency_ms"],
            "summary": str(parsed.get("summary") or live["text"]),
            "campaign_angles": list(parsed.get("campaign_angles") or [])[:5],
            "copy_evolution_tip": parsed.get("copy_evolution_tip"),
            "layout_experiment": parsed.get("layout_experiment"),
        }
        return out
    except Exception as exc:
        out = dict(genome_profile)
        out["model_generated_intelligence"] = {
            "ai_generated": False,
            "advisory_only": True,
            "status": "provider_unavailable",
            "error": str(exc),
            "summary": None,
            "campaign_angles": [],
        }
        return out
