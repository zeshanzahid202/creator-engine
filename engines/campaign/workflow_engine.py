"""
Creator Engine — Centralized Creative Production DAG Engine (`engines.campaign.workflow_engine`)
Orchestrates real dependencies across Brief -> BrandDNA -> Copy -> SceneGraph -> Reflow -> QualityGate -> Render/ZIP
with conditional steps, persistent step state, cancellation checks, and failure retry/resume.
"""

from __future__ import annotations

import copy
import os
import time
import uuid
from typing import Any, Callable, Dict, List, Optional

from engines.intelligence.provider_registry import generate_structured_copy
from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.quality.quality_gate import evaluate_scene_quality
from engines.reflow.reflow_solver import compute_scene_hash, get_scene_templates, reflow_scene_graph
from engines.reflow.scene_graph import validate_scene_graph
from engines.rendering.creative_renderer import (
    build_creative_zip_package,
    render_scene_raster,
    render_scene_to_svg,
)

WORKFLOW_DAG_STEPS: List[Dict[str, Any]] = [
    {"key": "brief_validation", "title": "Brief Validation", "depends_on": []},
    {"key": "brand_dna_check", "title": "BrandDNA Resolution", "depends_on": ["brief_validation"]},
    {"key": "copy_generation", "title": "Content Copy Generation", "depends_on": ["brief_validation", "brand_dna_check"]},
    {"key": "scene_composition", "title": "SceneGraph Composition", "depends_on": ["brand_dna_check", "copy_generation"]},
    {"key": "cross_format_reflow", "title": "Cross-Format Layout Reflow", "depends_on": ["scene_composition"]},
    {"key": "quality_gate", "title": "Deterministic QualityGate", "depends_on": ["cross_format_reflow", "brand_dna_check"]},
    {"key": "rendering_and_package", "title": "Artifact Rendering & ZIP Export", "depends_on": ["quality_gate"]},
]


async def execute_production_workflow(
    brief: Dict[str, Any],
    output_dir: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    existing_steps: Optional[List[Dict[str, Any]]] = None,
    resume_from_step: Optional[str] = None,
    cancel_check: Optional[Callable[[], bool]] = None,
) -> Dict[str, Any]:
    """
    Execute the 7-step production DAG deterministically and record exact step states.
    Supports resume/retry from any step and honest failure reporting if an error occurs.
    """
    state_by_key: Dict[str, Dict[str, Any]] = {}
    if existing_steps:
        for st in existing_steps:
            state_by_key[st["step_key"]] = copy.deepcopy(st)

    steps_out: List[Dict[str, Any]] = []
    for meta in WORKFLOW_DAG_STEPS:
        k = meta["key"]
        prev = state_by_key.get(k)
        if prev and resume_from_step and prev.get("status") == "completed" and k != resume_from_step:
            steps_out.append(prev)
        else:
            steps_out.append(
                {
                    "step_key": k,
                    "title": meta["title"],
                    "depends_on": list(meta["depends_on"]),
                    "status": "pending",
                    "duration_ms": 0.0,
                    "output_summary": {},
                    "error": None,
                }
            )

    context: Dict[str, Any] = {}
    skip_render = bool(brief.get("skip_render", False))
    simulate_failure_at = brief.get("simulate_failure_step")

    overall_status = "completed"
    step_map = {s["step_key"]: s for s in steps_out}

    for step in steps_out:
        key = step["step_key"]
        was_completed = step["status"] == "completed"
        if was_completed and key == "rendering_and_package":
            continue

        if cancel_check and cancel_check():
            step["status"] = "cancelled"
            overall_status = "cancelled"
            continue

        unmet = [dep for dep in step["depends_on"] if step_map[dep]["status"] not in ("completed", "skipped")]
        if unmet and not was_completed:
            step["status"] = "skipped"
            step["error"] = f"Skipped because upstream dependencies did not complete: {', '.join(unmet)}"
            if overall_status == "completed":
                overall_status = "failed"
            continue

        if key == "rendering_and_package" and skip_render:
            step["status"] = "skipped"
            step["output_summary"] = {"reason": "skip_render=True"}
            continue

        t0 = time.perf_counter()
        if not was_completed:
            step["status"] = "running"
        try:
            if not was_completed and simulate_failure_at == key:
                raise RuntimeError(f"Injected failure at step '{key}' for recovery validation.")

            if key == "brief_validation":
                campaign_name = str(brief.get("campaign_name") or "").strip()
                offer = str(brief.get("offer") or "").strip()
                objective = str(brief.get("objective") or "Brand awareness").strip()
                if not campaign_name or not offer:
                    raise ValueError("Workflow brief requires non-empty 'campaign_name' and 'offer'.")
                ctx_payload = {
                    "campaign_name": campaign_name,
                    "offer": offer,
                    "objective": objective,
                    "audience": str(brief.get("audience") or "Creative teams"),
                    "cta": str(brief.get("cta") or "Explore Now"),
                    "aspect_ratio": str(brief.get("aspect_ratio") or "1:1"),
                    "template_id": str(brief.get("template_id") or "tpl_product_launch"),
                    "generation_mode": str(brief.get("generation_mode") or "deterministic"),
                }
                context.update(ctx_payload)
                step["output_summary"] = {"validated": True, "aspect_ratio": ctx_payload["aspect_ratio"], "_ctx": ctx_payload}

            elif key == "brand_dna_check":
                if brand_dna_input is not None:
                    bdna = brand_dna_input if isinstance(brand_dna_input, BrandDNAV1) else validate_brand_dna(brand_dna_input)
                    context["brand_dna"] = bdna.model_dump()
                    summary = {"brand_name": bdna.brandName, "brand_version_id": bdna.brandVersionId, "governed": True}
                else:
                    context["brand_dna"] = None
                    summary = {"brand_name": "Generic Workspace", "governed": False}
                step["output_summary"] = {**summary, "_ctx": {"brand_dna": context["brand_dna"]}}

            elif key == "copy_generation":
                bdna_dict = context.get("brand_dna")
                brand_name = bdna_dict["brandName"] if bdna_dict else "Creator Brand"
                tone = bdna_dict["advisoryGuidance"]["voiceTone"] if bdna_dict else "authoritative"
                copy_res = await generate_structured_copy(
                    topic=context["offer"],
                    objective=context["objective"],
                    doc_type="social_caption",
                    brand_name=brand_name,
                    tone=tone,
                    cta=context["cta"],
                    mode=context.get("generation_mode", "deterministic"),
                )
                context["copy_res"] = copy_res
                step["output_summary"] = {
                    "generation_mode": copy_res["generation_mode"],
                    "title": copy_res["title"],
                    "_ctx": {"copy_res": copy_res},
                }

            elif key == "scene_composition":
                templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
                base = copy.deepcopy(templates.get(context["template_id"], templates["tpl_product_launch"]))
                base["id"] = f"scn_wf_{uuid.uuid4().hex[:8]}"
                bdna_dict = context.get("brand_dna")
                if bdna_dict:
                    base["brandVersionId"] = bdna_dict["brandVersionId"]
                brand_title = bdna_dict["brandName"] if bdna_dict else "Creator Brand"
                for lyr in base["layers"]:
                    role = lyr["role"]
                    c = lyr.setdefault("content", {})
                    if role == "kicker":
                        c["text"] = f"{brand_title.upper()} · {context['audience'].upper()[:20]}"
                    elif role == "headline":
                        c["text"] = context["offer"][:110]
                    elif role == "subtext":
                        c["text"] = f"{context['campaign_name']}: {context['objective']}"[:140]
                    elif role == "cta_container":
                        c["text"] = context["cta"][:24]
                    elif role == "brand_logo":
                        c["assetId"] = None
                validate_scene_graph(base)
                context["scene_base"] = base
                step["output_summary"] = {"scene_id": base["id"], "layer_count": len(base["layers"]), "_ctx": {"scene_base": base}}

            elif key == "cross_format_reflow":
                reflowed = reflow_scene_graph(
                    context["scene_base"],
                    target_aspect=context["aspect_ratio"],
                    brand_dna_input=context.get("brand_dna"),
                )
                context["scene_reflowed"] = reflowed
                step["output_summary"] = {
                    "width": reflowed["canvas"]["width"],
                    "height": reflowed["canvas"]["height"],
                    "aspect_ratio": reflowed["canvas"]["aspectRatio"],
                    "_ctx": {"scene_reflowed": reflowed},
                }

            elif key == "quality_gate":
                copy_res = context.get("copy_res") or {}
                qg = evaluate_scene_quality(
                    context["scene_reflowed"],
                    brand_dna_input=context.get("brand_dna"),
                    extra_text_checks=[copy_res.get("body", "")],
                )
                scn = copy.deepcopy(context["scene_reflowed"])
                scn["provenance"]["qualityGateScore"] = qg["score"]
                scn["provenance"]["contentHash"] = compute_scene_hash(scn)
                context["scene_reflowed"] = scn
                context["quality_gate"] = qg
                step["output_summary"] = {
                    "passed": qg["passed"],
                    "score": qg["score"],
                    "blocking_count": qg["blocking_count"],
                    "warning_count": qg["warning_count"],
                    "_ctx": {"scene_reflowed": scn, "quality_gate": qg},
                }

            elif key == "rendering_and_package":
                os.makedirs(output_dir, exist_ok=True)
                scn = context["scene_reflowed"]
                bdna = context.get("brand_dna")
                svg_p = os.path.join(output_dir, "workflow_asset.svg")
                png_p = os.path.join(output_dir, "workflow_asset.png")
                zip_p = os.path.join(output_dir, "workflow_deliverable.zip")
                svg_res = render_scene_to_svg(scn, svg_p, brand_dna_input=bdna)
                png_res = render_scene_raster(scn, png_p, image_format="png", brand_dna_input=bdna)
                zip_res = build_creative_zip_package(
                    zip_p,
                    files={"scene.svg": svg_p, "scene.png": png_p},
                    manifest={
                        "campaign_name": context["campaign_name"],
                        "aspect_ratio": context["aspect_ratio"],
                        "quality_gate": context.get("quality_gate"),
                    },
                )
                context["artifacts"] = {"svg": svg_res, "png": png_res, "zip": zip_res}
                step["output_summary"] = {
                    "svg_path": svg_res["file_path"],
                    "png_path": png_res["file_path"],
                    "zip_path": zip_res["file_path"],
                    "zip_size_bytes": zip_res["file_size_bytes"],
                }

            step["status"] = "completed"
        except Exception as exc:
            step["status"] = "failed"
            step["error"] = str(exc)
            overall_status = "failed"
        finally:
            step["duration_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)

    clean_steps = []
    for st in steps_out:
        copied = copy.deepcopy(st)
        if isinstance(copied.get("output_summary"), dict):
            copied["output_summary"].pop("_ctx", None)
        clean_steps.append(copied)

    return {
        "status": overall_status,
        "steps": clean_steps,
        "scene": context.get("scene_reflowed"),
        "quality_gate": context.get("quality_gate"),
        "artifacts": context.get("artifacts", {}),
    }
