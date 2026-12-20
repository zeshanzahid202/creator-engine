"""
Creator Engine — Batch Creative Production Engine (`engines.campaign.batch_engine`)
Parses CSV or structured JSON rows across five production modes:
- `catalog` (product SKU/price/title variations)
- `multilingual` (locale-aware variations + automatic RTL alignment)
- `resize` (adaptive multi-format resizing across 8 layout presets & custom WxH)
- `text_substitution` (arbitrary {{variable}} substitution)
- `theme` (per-row palette / visual theme variations)

Supports dry-run preview BEFORE rendering, per-item approval filtering, progress
callbacks, single-row retries, BrandDNA + Visual QualityGate checks, real PNG/SVG
rendering, and verified manifest ZIP packaging.
"""

from __future__ import annotations

import copy
import csv
import io
import os
import re
from typing import Any, Callable, Dict, List, Optional

from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import compute_scene_hash, get_scene_templates, reflow_scene_graph
from engines.reflow.scene_graph import validate_scene_graph
from engines.rendering.creative_renderer import (
    build_creative_zip_package,
    render_scene_raster,
    render_scene_to_svg,
)

_VAR_RE = re.compile(r"\{\{\s*([A-Za-z0-9_.-]+)\s*\}\}")
RTL_LOCALES = {"ar", "ur", "he", "fa", "ps"}


def parse_batch_csv(csv_text: str) -> List[Dict[str, Any]]:
    """Parse UTF-8 CSV content into structured item dictionaries cleanly."""
    text = (csv_text or "").strip()
    if not text:
        raise ValueError("Batch CSV input cannot be empty.")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV input must include a header row.")
    rows: List[Dict[str, Any]] = []
    for row in reader:
        cleaned = {str(k).strip(): (str(v).strip() if v is not None else "") for k, v in row.items() if k is not None}
        if any(cleaned.values()):
            rows.append(cleaned)
    if not rows:
        raise ValueError("No non-empty data rows found in CSV input.")
    return rows


def substitute_scene_variables(scene_dict: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
    """
    Apply deterministic {{key}} substitution, catalog fields (sku/price/title),
    multilingual RTL hints, and optional theme color overrides across scene layers.
    """
    cloned = copy.deepcopy(scene_dict)
    norm_vars = {str(k).strip().lower(): str(v) for k, v in variables.items() if v is not None}

    # Catalog convenience mapping
    if not norm_vars.get("headline") and norm_vars.get("product_name"):
        norm_vars["headline"] = norm_vars["product_name"]
    if not norm_vars.get("subtext") and norm_vars.get("price"):
        desc = norm_vars.get("description") or norm_vars.get("subtitle") or "Limited Drop"
        norm_vars["subtext"] = f"{desc} · {norm_vars['price']}"
    if not norm_vars.get("kicker") and norm_vars.get("sku"):
        norm_vars["kicker"] = f"SKU {norm_vars['sku']}"

    locale = (norm_vars.get("locale") or norm_vars.get("language") or "en").split("-")[0].lower()
    is_rtl = locale in RTL_LOCALES or norm_vars.get("rtl", "").lower() == "true"

    # Optional theme color overrides (#RRGGBB)
    bg_hex = norm_vars.get("theme_background")
    primary_hex = norm_vars.get("theme_primary")
    accent_hex = norm_vars.get("theme_accent")
    text_hex = norm_vars.get("theme_text")
    if bg_hex and bg_hex.startswith("#") and len(bg_hex) == 7:
        cloned.setdefault("canvas", {}).setdefault("background", {})["value"] = bg_hex

    def _replace_str(text: str) -> str:
        return _VAR_RE.sub(lambda m: norm_vars.get(m.group(1).strip().lower(), m.group(0)), text)

    for lyr in cloned.get("layers", []):
        role = lyr.get("role")
        content = lyr.setdefault("content", {})
        style = lyr.setdefault("style", {})
        cur_text = content.get("text")
        if cur_text and "{{" in cur_text:
            content["text"] = _replace_str(cur_text)
        elif role == "headline" and norm_vars.get("headline"):
            content["text"] = norm_vars["headline"][:120]
        elif role == "subtext" and norm_vars.get("subtext"):
            content["text"] = norm_vars["subtext"][:160]
        elif role == "kicker" and norm_vars.get("kicker"):
            content["text"] = norm_vars["kicker"][:64]
        elif role == "cta_container" and norm_vars.get("cta"):
            content["text"] = norm_vars["cta"][:28]
        elif role == "hero_media" and norm_vars.get("hero_asset_id"):
            content["assetId"] = norm_vars["hero_asset_id"]

        if is_rtl and lyr.get("type") == "text":
            style["align"] = "right"
        if primary_hex and primary_hex.startswith("#") and len(primary_hex) == 7 and role == "cta_container":
            style["fill"] = primary_hex
        if accent_hex and accent_hex.startswith("#") and len(accent_hex) == 7 and role == "kicker":
            style["fill"] = accent_hex
        if text_hex and text_hex.startswith("#") and len(text_hex) == 7 and role in ("headline", "subtext", "disclaimer"):
            style["fill"] = text_hex
    return cloned


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "item").lower()).strip("-")
    return slug[:36] or "item"


def _prepare_row_scene(
    *,
    idx: int,
    row: Dict[str, Any],
    base_scene: Dict[str, Any],
    aspect_ratio: str,
    target_format: Optional[str],
    brand_dna: Optional[BrandDNAV1],
) -> Dict[str, Any]:
    row_label = str(row.get("slug") or row.get("sku") or row.get("name") or row.get("product_name") or row.get("headline") or f"item_{idx}")
    row_slug = _slugify(row_label)
    row_fmt = str(row.get("target_format") or row.get("format") or target_format or "").strip() or None
    target_ar = str(row.get("aspect_ratio") or aspect_ratio or "1:1").strip()
    cw = int(row["custom_width"]) if str(row.get("custom_width") or "").isdigit() else None
    ch = int(row["custom_height"]) if str(row.get("custom_height") or "").isdigit() else None

    if row.get("force_fail") is True or str(row.get("force_fail", "")).lower() == "true":
        raise ValueError("Simulated item validation error (force_fail=true).")

    raw = substitute_scene_variables(base_scene, row)
    raw["id"] = f"scn_batch_{idx:03d}_{row_slug[:12]}"
    if brand_dna:
        raw["brandVersionId"] = brand_dna.brandVersionId

    reflowed = reflow_scene_graph(
        raw,
        target_aspect=target_ar,
        brand_dna_input=brand_dna,
        target_format=row_fmt,
        custom_width=cw,
        custom_height=ch,
    )
    qg = evaluate_scene_quality(reflowed, brand_dna_input=brand_dna)
    reflowed["provenance"]["qualityGateScore"] = qg["score"]
    reflowed["provenance"]["contentHash"] = compute_scene_hash(reflowed)
    validate_scene_graph(reflowed)

    locale = str(row.get("locale") or row.get("language") or "en").strip() or "en"
    headline_txt = next((l.get("content", {}).get("text") for l in reflowed["layers"] if l.get("role") == "headline"), "")
    return {
        "row_index": idx,
        "slug": row_slug,
        "aspect_ratio": reflowed["canvas"]["aspectRatio"],
        "target_format": row_fmt,
        "locale": locale,
        "width": reflowed["canvas"]["width"],
        "height": reflowed["canvas"]["height"],
        "resolved_headline": headline_txt,
        "scene": reflowed,
        "quality_gate": qg,
    }


def preview_batch_variations(
    batch_name: str,
    rows: List[Dict[str, Any]],
    template_id: str = "tpl_product_launch",
    aspect_ratio: str = "1:1",
    campaign_mode: str = "catalog",
    target_format: Optional[str] = None,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    base_scene_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Execute non-destructive dry-run preview of all CSV/JSON batch variations without
    writing raster files, so operators can review QualityGate metrics and approve items.
    """
    if not rows:
        raise ValueError("Batch preview requires at least one item row.")
    if len(rows) > 100:
        raise ValueError("Batch size limit is 100 items per run to respect workstation memory bounds.")

    brand_dna: Optional[BrandDNAV1] = None
    if brand_dna_input is not None:
        brand_dna = brand_dna_input if isinstance(brand_dna_input, BrandDNAV1) else validate_brand_dna(brand_dna_input)

    templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
    base_scene = copy.deepcopy(base_scene_override or templates.get(template_id, templates["tpl_product_launch"]))

    previews: List[Dict[str, Any]] = []
    valid_count = 0
    for idx, row in enumerate(rows, start=1):
        try:
            prep = _prepare_row_scene(
                idx=idx,
                row=row,
                base_scene=base_scene,
                aspect_ratio=aspect_ratio,
                target_format=target_format,
                brand_dna=brand_dna,
            )
            valid_count += 1
            previews.append({
                "row_index": idx,
                "slug": prep["slug"],
                "campaign_mode": campaign_mode,
                "locale": prep["locale"],
                "target_format": prep["target_format"],
                "aspect_ratio": prep["aspect_ratio"],
                "dimensions": f"{prep['width']}x{prep['height']}",
                "resolved_headline": prep["resolved_headline"],
                "quality_score": prep["quality_gate"]["score"],
                "blocking_violations": prep["quality_gate"]["blocking_count"],
                "valid": True,
                "error": None,
            })
        except Exception as exc:
            previews.append({
                "row_index": idx,
                "slug": _slugify(str(row.get("slug") or f"item_{idx}")),
                "campaign_mode": campaign_mode,
                "locale": str(row.get("locale") or "en"),
                "target_format": row.get("target_format") or target_format,
                "aspect_ratio": str(row.get("aspect_ratio") or aspect_ratio),
                "dimensions": None,
                "resolved_headline": None,
                "quality_score": None,
                "blocking_violations": None,
                "valid": False,
                "error": str(exc),
            })

    return {
        "batch_name": batch_name,
        "campaign_mode": campaign_mode,
        "total_items": len(rows),
        "valid_items": valid_count,
        "invalid_items": len(rows) - valid_count,
        "items": previews,
    }


def execute_batch_generation(
    batch_name: str,
    rows: List[Dict[str, Any]],
    output_dir: str,
    template_id: str = "tpl_product_launch",
    aspect_ratio: str = "1:1",
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    base_scene_override: Optional[Dict[str, Any]] = None,
    naming_pattern: str = "{batch}_{index}_{slug}_{aspect}",
    campaign_mode: str = "catalog",
    target_format: Optional[str] = None,
    approved_indices: Optional[List[int]] = None,
    progress_callback: Optional[Callable[[int, int, str], None]] = None,
) -> Dict[str, Any]:
    """Render an entire structured batch of creatives into real PNG/SVG/ZIP files."""
    if not rows:
        raise ValueError("Batch requires at least one item row.")
    if len(rows) > 100:
        raise ValueError("Batch size limit is 100 items per run to respect workstation memory bounds.")

    brand_dna: Optional[BrandDNAV1] = None
    if brand_dna_input is not None:
        brand_dna = brand_dna_input if isinstance(brand_dna_input, BrandDNAV1) else validate_brand_dna(brand_dna_input)

    templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
    base_scene = copy.deepcopy(base_scene_override or templates.get(template_id, templates["tpl_product_launch"]))

    os.makedirs(output_dir, exist_ok=True)
    batch_slug = _slugify(batch_name)

    item_results: List[Dict[str, Any]] = []
    zip_files: Dict[str, str] = {}
    succeeded = 0
    failed = 0
    approved_filter = set(approved_indices) if approved_indices is not None else None

    for idx, row in enumerate(rows, start=1):
        row_label = str(row.get("slug") or row.get("sku") or row.get("name") or row.get("headline") or f"item_{idx}")
        row_slug = _slugify(row_label)
        target_ar = str(row.get("aspect_ratio") or aspect_ratio).strip()

        if approved_filter is not None and idx not in approved_filter:
            item_results.append({
                "row_index": idx,
                "status": "skipped",
                "approval_status": "rejected",
                "campaign_mode": campaign_mode,
                "target_locale": str(row.get("locale") or "en"),
                "target_format": row.get("target_format") or target_format,
                "slug": row_slug,
                "aspect_ratio": target_ar,
                "quality_score": None,
                "blocking_violations": None,
                "svg_file": None,
                "png_file": None,
                "png_sha256": None,
                "input_vars": row,
                "error": "Skipped because item was excluded from approved batch selection.",
            })
            continue

        try:
            prep = _prepare_row_scene(
                idx=idx,
                row=row,
                base_scene=base_scene,
                aspect_ratio=target_ar,
                target_format=target_format,
                brand_dna=brand_dna,
            )
            reflowed = prep["scene"]
            qg = prep["quality_gate"]
            eff_ar = prep["aspect_ratio"]
            aspect_slug = eff_ar.replace(":", "x").replace(".", "_")

            file_stem = (
                naming_pattern.format(batch=batch_slug, index=f"{idx:03d}", slug=prep["slug"], aspect=aspect_slug)
            )
            file_stem = re.sub(r"[^A-Za-z0-9_-]", "_", file_stem)
            svg_name = f"{file_stem}.svg"
            png_name = f"{file_stem}.png"
            svg_path = os.path.join(output_dir, svg_name)
            png_path = os.path.join(output_dir, png_name)

            svg_res = render_scene_to_svg(reflowed, svg_path, brand_dna_input=brand_dna)
            png_res = render_scene_raster(reflowed, png_path, image_format="png", brand_dna_input=brand_dna)
            zip_files[svg_name] = svg_path
            zip_files[png_name] = png_path

            succeeded += 1
            if progress_callback:
                progress_callback(idx, len(rows), "completed")
            item_results.append(
                {
                    "row_index": idx,
                    "status": "completed",
                    "approval_status": "approved" if approved_filter is not None else "pending",
                    "campaign_mode": campaign_mode,
                    "target_locale": prep["locale"],
                    "target_format": prep["target_format"],
                    "slug": prep["slug"],
                    "aspect_ratio": eff_ar,
                    "quality_score": qg["score"],
                    "blocking_violations": qg["blocking_count"],
                    "svg_file": svg_name,
                    "png_file": png_name,
                    "png_sha256": png_res["sha256"],
                    "svg_size_bytes": svg_res["file_size_bytes"],
                    "png_size_bytes": png_res["file_size_bytes"],
                    "preview": {
                        "dimensions": f"{prep['width']}x{prep['height']}",
                        "resolved_headline": prep["resolved_headline"],
                        "locale": prep["locale"],
                    },
                    "input_vars": row,
                    "error": None,
                }
            )
        except Exception as exc:
            failed += 1
            if progress_callback:
                progress_callback(idx, len(rows), "failed")
            item_results.append(
                {
                    "row_index": idx,
                    "status": "failed",
                    "approval_status": "pending",
                    "campaign_mode": campaign_mode,
                    "target_locale": str(row.get("locale") or "en"),
                    "target_format": row.get("target_format") or target_format,
                    "slug": row_slug,
                    "aspect_ratio": target_ar,
                    "quality_score": None,
                    "blocking_violations": None,
                    "svg_file": None,
                    "png_file": None,
                    "png_sha256": None,
                    "preview": {},
                    "input_vars": row,
                    "error": str(exc),
                }
            )

    zip_info: Optional[Dict[str, Any]] = None
    if zip_files:
        zip_path = os.path.join(output_dir, f"{batch_slug}_bundle.zip")
        zip_info = build_creative_zip_package(
            zip_path,
            files=zip_files,
            manifest={
                "batch_name": batch_name,
                "campaign_mode": campaign_mode,
                "total_rows": len(rows),
                "succeeded": succeeded,
                "failed": failed,
                "items": [{k: v for k, v in it.items() if k != "input_vars"} for it in item_results],
            },
        )

    return {
        "batch_name": batch_name,
        "campaign_mode": campaign_mode,
        "status": "completed" if failed == 0 else ("partial" if succeeded > 0 else "failed"),
        "total_items": len(rows),
        "succeeded_items": succeeded,
        "failed_items": failed,
        "items": item_results,
        "zip_package": zip_info,
    }
