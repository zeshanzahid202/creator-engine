"""
Creator Engine — Batch Creative Automation Engine (`engines.campaign.batch_engine`)
Parses CSV or structured JSON rows, performs deterministic {{variable}} template substitution
on SceneGraph v1.0, validates with BrandDNA + QualityGate, renders real PNG/SVG artifacts with
consistent naming, supports single-row retries, and packages succeeded outputs into ZIP.
"""

from __future__ import annotations

import copy
import csv
import io
import os
import re
from typing import Any, Dict, List, Optional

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
    """Apply deterministic {{key}} substitution across scene text layers cleanly."""
    cloned = copy.deepcopy(scene_dict)
    norm_vars = {str(k).strip().lower(): str(v) for k, v in variables.items() if v is not None}

    def _replace_str(text: str) -> str:
        return _VAR_RE.sub(lambda m: norm_vars.get(m.group(1).strip().lower(), m.group(0)), text)

    for lyr in cloned.get("layers", []):
        role = lyr.get("role")
        content = lyr.setdefault("content", {})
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
    return cloned


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "item").lower()).strip("-")
    return slug[:36] or "item"


def execute_batch_generation(
    batch_name: str,
    rows: List[Dict[str, Any]],
    output_dir: str,
    template_id: str = "tpl_product_launch",
    aspect_ratio: str = "1:1",
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    base_scene_override: Optional[Dict[str, Any]] = None,
    naming_pattern: str = "{batch}_{index}_{slug}_{aspect}",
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
    aspect_slug = aspect_ratio.replace(":", "x").replace(".", "_")

    item_results: List[Dict[str, Any]] = []
    zip_files: Dict[str, str] = {}
    succeeded = 0
    failed = 0

    for idx, row in enumerate(rows, start=1):
        row_label = str(row.get("slug") or row.get("name") or row.get("headline") or f"item_{idx}")
        row_slug = _slugify(row_label)
        target_ar = str(row.get("aspect_ratio") or aspect_ratio).strip()
        try:
            if row.get("force_fail") is True or str(row.get("force_fail", "")).lower() == "true":
                raise ValueError("Simulated item validation error (force_fail=true).")

            raw = substitute_scene_variables(base_scene, row)
            raw["id"] = f"scn_batch_{idx:03d}_{row_slug[:12]}"
            if brand_dna:
                raw["brandVersionId"] = brand_dna.brandVersionId

            reflowed = reflow_scene_graph(raw, target_aspect=target_ar, brand_dna_input=brand_dna)
            qg = evaluate_scene_quality(reflowed, brand_dna_input=brand_dna)
            reflowed["provenance"]["qualityGateScore"] = qg["score"]
            reflowed["provenance"]["contentHash"] = compute_scene_hash(reflowed)
            validate_scene_graph(reflowed)

            file_stem = (
                naming_pattern.format(batch=batch_slug, index=f"{idx:03d}", slug=row_slug, aspect=aspect_slug)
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
            item_results.append(
                {
                    "row_index": idx,
                    "status": "completed",
                    "slug": row_slug,
                    "aspect_ratio": target_ar,
                    "quality_score": qg["score"],
                    "blocking_violations": qg["blocking_count"],
                    "svg_file": svg_name,
                    "png_file": png_name,
                    "png_sha256": png_res["sha256"],
                    "svg_size_bytes": svg_res["file_size_bytes"],
                    "png_size_bytes": png_res["file_size_bytes"],
                    "input_vars": row,
                    "error": None,
                }
            )
        except Exception as exc:
            failed += 1
            item_results.append(
                {
                    "row_index": idx,
                    "status": "failed",
                    "slug": row_slug,
                    "aspect_ratio": target_ar,
                    "quality_score": None,
                    "blocking_violations": None,
                    "svg_file": None,
                    "png_file": None,
                    "png_sha256": None,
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
                "total_rows": len(rows),
                "succeeded": succeeded,
                "failed": failed,
                "items": [{k: v for k, v in it.items() if k != "input_vars"} for it in item_results],
            },
        )

    return {
        "batch_name": batch_name,
        "status": "completed" if failed == 0 else ("partial" if succeeded > 0 else "failed"),
        "total_items": len(rows),
        "succeeded_items": succeeded,
        "failed_items": failed,
        "items": item_results,
        "zip_package": zip_info,
    }
