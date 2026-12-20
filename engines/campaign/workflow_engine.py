"""
Creator Engine — Advanced Visual Workflow Automation & DAG Engine (`engines.campaign.workflow_engine`)

Supports two cohesive execution modes:
1. `execute_production_workflow(...)`: Deterministic 7-step Brief -> BrandDNA -> Copy ->
   SceneGraph -> Reflow -> QualityGate -> Render/ZIP pipeline (100% backward compatible).
2. `execute_visual_workflow_graph(...)`: Full 10-node visual DAG engine supporting:
   - Triggers (`manual`, `brief_created`, `approval_granted`, `csv_upload`, `schedule`)
   - Conditions (branch evaluation on runtime context)
   - AI Generation (live provider or explicit deterministic copy synthesis)
   - Asset Processing (real OpenCV image pipeline or asset validation)
   - Design Generation (SceneGraph v1.0 + Adaptive Layout Reflow)
   - Brand Validation (QualityGate + BrandDNA + optional auto-fix)
   - Review & Approval (approval gate pause & resume)
   - Batch Processing (CSV/structured rows -> verified bundle)
   - Export (SVG, PNG, ZIP package emission)
   - Notifications (structured workspace notifications)
   Plus bounded retries, cancellation checks, failure snapshot recovery, and reusable recipes.
"""

from __future__ import annotations

import copy
import os
import time
import uuid
from typing import Any, Callable, Dict, List, Optional

from engines.campaign.batch_engine import execute_batch_generation
from engines.enhancement.image_studio import process_image_pipeline
from engines.intelligence.provider_registry import generate_structured_copy
from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.quality.quality_gate import apply_quality_auto_fixes, evaluate_scene_quality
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

WORKFLOW_NODE_CATALOG: List[Dict[str, Any]] = [
    {"type": "trigger", "label": "Trigger", "category": "entry", "description": "Starts execution manually or from a brief, approval, schedule, or CSV event.", "default_config": {"trigger_type": "manual"}},
    {"type": "condition", "label": "Condition Branch", "category": "logic", "description": "Evaluates a runtime rule (e.g., quality_score >= 80) to route true/false branches.", "default_config": {"field": "quality_score", "operator": ">=", "value": 80}},
    {"type": "ai_generation", "label": "AI / Copy Generation", "category": "intelligence", "description": "Generates structured copy using configured live AI providers or explicit deterministic engine.", "default_config": {"doc_type": "social_caption", "mode": "deterministic"}},
    {"type": "asset_processing", "label": "Asset Processing", "category": "media", "description": "Transforms workspace imagery via OpenCV (resize, aspect convert, filter preset, quality).", "default_config": {"filter_preset": "none", "aspect_ratio": "keep"}},
    {"type": "design_generation", "label": "Design Generation", "category": "design", "description": "Composes an editable SceneGraph v1.0 layout adapted to target aspect or format profile.", "default_config": {"template_id": "tpl_product_launch", "aspect_ratio": "1:1"}},
    {"type": "brand_validation", "label": "Brand & QualityGate", "category": "quality", "description": "Validates BrandDNA and runs all 9 measurable Visual Quality Intelligence checks.", "default_config": {"min_score": 80, "auto_fix": True}},
    {"type": "review_approval", "label": "Review & Approval Gate", "category": "governance", "description": "Pauses for reviewer approval unless auto_approve_if_passed is enabled.", "default_config": {"auto_approve_if_passed": True, "reviewer_role": "reviewer"}},
    {"type": "batch_processing", "label": "Batch Processing", "category": "scale", "description": "Runs multi-row creative variation generation and packages verified artifacts.", "default_config": {"aspect_ratio": "1:1"}},
    {"type": "export", "label": "Export & ZIP Node", "category": "delivery", "description": "Renders final SVG, PNG, and verified manifest ZIP bundle.", "default_config": {"formats": ["svg", "png", "zip"]}},
    {"type": "notification", "label": "Notification", "category": "delivery", "description": "Emits structured completion or escalation alerts cleanly.", "default_config": {"channel": "workspace_inbox", "message": "Workflow run completed."}},
]

REUSABLE_WORKFLOW_RECIPES: List[Dict[str, Any]] = [
    {
        "recipe_id": "campaign_launch_pipeline",
        "name": "Governed Campaign Launch Pipeline",
        "description": "Trigger -> Copy Gen -> Design Gen -> QualityGate (auto-fix) -> Approval -> Export ZIP -> Notify.",
        "trigger_type": "brief_created",
        "nodes": [
            {"id": "n_trig", "type": "trigger", "label": "Brief Created Trigger", "x": 40, "y": 80, "config": {"trigger_type": "brief_created"}},
            {"id": "n_copy", "type": "ai_generation", "label": "Copy Generation", "x": 240, "y": 80, "config": {"doc_type": "social_caption", "mode": "deterministic"}},
            {"id": "n_design", "type": "design_generation", "label": "Design + Reflow", "x": 440, "y": 80, "config": {"template_id": "tpl_product_launch", "aspect_ratio": "1:1"}},
            {"id": "n_qg", "type": "brand_validation", "label": "QualityGate + BrandDNA", "x": 640, "y": 80, "config": {"min_score": 80, "auto_fix": True}},
            {"id": "n_app", "type": "review_approval", "label": "Approval Gate", "x": 840, "y": 80, "config": {"auto_approve_if_passed": True}},
            {"id": "n_exp", "type": "export", "label": "Render & ZIP Export", "x": 1040, "y": 80, "config": {"formats": ["svg", "png", "zip"]}},
            {"id": "n_not", "type": "notification", "label": "Completion Alert", "x": 1240, "y": 80, "config": {"channel": "workspace_inbox", "message": "Campaign package ready for review."}},
        ],
        "edges": [
            {"id": "e1", "source": "n_trig", "target": "n_copy", "branch": "always"},
            {"id": "e2", "source": "n_copy", "target": "n_design", "branch": "always"},
            {"id": "e3", "source": "n_design", "target": "n_qg", "branch": "always"},
            {"id": "e4", "source": "n_qg", "target": "n_app", "branch": "always"},
            {"id": "e5", "source": "n_app", "target": "n_exp", "branch": "always"},
            {"id": "e6", "source": "n_exp", "target": "n_not", "branch": "always"},
        ],
    },
    {
        "recipe_id": "conditional_approval_export",
        "name": "Conditional Quality-Routed Delivery",
        "description": "Validates quality score and routes >= 85 directly to export or < 85 to manual review escalation.",
        "trigger_type": "manual",
        "nodes": [
            {"id": "n_trig", "type": "trigger", "label": "Manual Trigger", "x": 40, "y": 110, "config": {"trigger_type": "manual"}},
            {"id": "n_copy", "type": "ai_generation", "label": "Draft Copy", "x": 220, "y": 110, "config": {"doc_type": "ad_copy", "mode": "deterministic"}},
            {"id": "n_design", "type": "design_generation", "label": "Build Story Layout", "x": 400, "y": 110, "config": {"template_id": "tpl_product_launch", "aspect_ratio": "9:16"}},
            {"id": "n_qg", "type": "brand_validation", "label": "QualityGate Check", "x": 580, "y": 110, "config": {"min_score": 85, "auto_fix": True}},
            {"id": "n_cond", "type": "condition", "label": "Score >= 85?", "x": 760, "y": 110, "config": {"field": "quality_score", "operator": ">=", "value": 85}},
            {"id": "n_exp", "type": "export", "label": "Verified Export", "x": 960, "y": 40, "config": {"formats": ["svg", "png", "zip"]}},
            {"id": "n_not", "type": "notification", "label": "Escalate Needs Work", "x": 960, "y": 190, "config": {"channel": "workspace_inbox", "message": "Score below threshold; routed to review."}},
        ],
        "edges": [
            {"id": "e1", "source": "n_trig", "target": "n_copy", "branch": "always"},
            {"id": "e2", "source": "n_copy", "target": "n_design", "branch": "always"},
            {"id": "e3", "source": "n_design", "target": "n_qg", "branch": "always"},
            {"id": "e4", "source": "n_qg", "target": "n_cond", "branch": "always"},
            {"id": "e5", "source": "n_cond", "target": "n_exp", "branch": "true"},
            {"id": "e6", "source": "n_cond", "target": "n_not", "branch": "false"},
        ],
    },
    {
        "recipe_id": "batch_catalog_and_notify",
        "name": "Batch Catalog Production & Notify",
        "description": "Generates structured multi-SKU batch exports followed by workspace notification.",
        "trigger_type": "csv_upload",
        "nodes": [
            {"id": "n_trig", "type": "trigger", "label": "CSV / Catalog Trigger", "x": 60, "y": 90, "config": {"trigger_type": "csv_upload"}},
            {"id": "n_batch", "type": "batch_processing", "label": "Render Catalog Batch", "x": 300, "y": 90, "config": {"aspect_ratio": "1:1"}},
            {"id": "n_not", "type": "notification", "label": "Batch Complete Alert", "x": 540, "y": 90, "config": {"channel": "workspace_inbox", "message": "Batch creative bundle generated."}},
        ],
        "edges": [
            {"id": "e1", "source": "n_trig", "target": "n_batch", "branch": "always"},
            {"id": "e2", "source": "n_batch", "target": "n_not", "branch": "always"},
        ],
    },
]


def get_workflow_node_catalog() -> List[Dict[str, Any]]:
    return copy.deepcopy(WORKFLOW_NODE_CATALOG)


def get_workflow_recipes() -> List[Dict[str, Any]]:
    return copy.deepcopy(REUSABLE_WORKFLOW_RECIPES)


def _eval_condition_rule(config: Dict[str, Any], ctx: Dict[str, Any]) -> bool:
    field = str(config.get("field") or "quality_score")
    op = str(config.get("operator") or ">=")
    expected = config.get("value", 80)

    if field == "quality_score":
        actual: Any = int((ctx.get("quality_gate") or {}).get("score") or 0)
    elif field == "quality_passed":
        actual = bool((ctx.get("quality_gate") or {}).get("passed", False))
    elif field == "has_offer":
        actual = bool((ctx.get("brief") or {}).get("offer"))
    elif field == "channel_count":
        actual = len((ctx.get("brief") or {}).get("channels") or [])
    else:
        actual = ctx.get(field) if field in ctx else (ctx.get("brief") or {}).get(field)

    if op == "==":
        return actual == expected
    if op == "!=":
        return actual != expected
    if op == "truthy":
        return bool(actual)
    try:
        a_num = float(actual or 0)
        e_num = float(expected or 0)
        if op == ">=":
            return a_num >= e_num
        if op == ">":
            return a_num > e_num
        if op == "<=":
            return a_num <= e_num
        if op == "<":
            return a_num < e_num
    except (TypeError, ValueError):
        return bool(actual)
    return bool(actual)


async def execute_visual_workflow_graph(
    *,
    nodes: List[Dict[str, Any]],
    edges: List[Dict[str, Any]],
    brief: Dict[str, Any],
    output_dir: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    existing_steps: Optional[List[Dict[str, Any]]] = None,
    resume_from_node_id: Optional[str] = None,
    max_retries: int = 2,
    cancel_check: Optional[Callable[[], bool]] = None,
    approved_nodes: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Execute an arbitrary topological DAG of visual workflow nodes with bounded retries,
    conditional branch evaluation, approval gating, cancellation, failure recovery,
    and structured notifications.
    """
    if not nodes:
        raise ValueError("Visual workflow graph must contain at least one node.")

    node_by_id = {str(n["id"]): copy.deepcopy(n) for n in nodes}
    incoming: Dict[str, List[Dict[str, Any]]] = {nid: [] for nid in node_by_id}
    for e in edges or []:
        tgt = str(e.get("target") or "")
        src = str(e.get("source") or "")
        if tgt in incoming and src in node_by_id:
            incoming[tgt].append(e)

    # Kahn topological sort preserving original declaration order when unlinked
    in_deg = {nid: len(incoming[nid]) for nid in node_by_id}
    queue = [str(n["id"]) for n in nodes if in_deg[str(n["id"])] == 0]
    ordered_ids: List[str] = []
    while queue:
        cur = queue.pop(0)
        ordered_ids.append(cur)
        for e in edges or []:
            if str(e.get("source")) == cur:
                tgt = str(e.get("target"))
                if tgt in in_deg:
                    in_deg[tgt] -= 1
                    if in_deg[tgt] == 0:
                        queue.append(tgt)
    if len(ordered_ids) != len(node_by_id):
        raise ValueError("Workflow graph contains a cycle or invalid edge reference.")

    prev_map = {s["step_key"]: copy.deepcopy(s) for s in (existing_steps or []) if s.get("step_key")}
    bdna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    ctx: Dict[str, Any] = {
        "brief": dict(brief or {}),
        "brand_dna": bdna.model_dump() if bdna else None,
        "copy_res": None,
        "scene": None,
        "quality_gate": None,
        "artifacts": {},
        "batch_result": None,
        "notifications": [],
        "branch_results": {},
    }

    steps_out: List[Dict[str, Any]] = []
    overall_status = "completed"
    total_retries = 0
    approved_set = set(approved_nodes or [])
    simulate_failure_at = brief.get("simulate_failure_step")

    # Restore previous step state before resume_from_node_id
    step_status: Dict[str, str] = {}
    found_resume = resume_from_node_id is None

    for nid in ordered_ids:
        node = node_by_id[nid]
        ntype = str(node.get("type") or "trigger")
        label = str(node.get("label") or ntype)
        cfg = dict(node.get("config") or {})
        prev = prev_map.get(nid)

        if nid == resume_from_node_id:
            found_resume = True

        # Preserve previously completed steps before resume point (and rehydrate minimal ctx)
        if not found_resume and prev and prev.get("status") == "completed":
            steps_out.append(prev)
            step_status[nid] = "completed"
            continue

        if cancel_check and cancel_check():
            step_rec = {
                "step_key": nid,
                "node_type": ntype,
                "title": label,
                "depends_on": [str(e["source"]) for e in incoming[nid]],
                "status": "cancelled",
                "attempts": 0,
                "duration_ms": 0.0,
                "output_summary": {},
                "error": "Cancelled by operator.",
            }
            steps_out.append(step_rec)
            step_status[nid] = "cancelled"
            overall_status = "cancelled"
            continue

        # Check incoming edges / conditional branches
        in_edges = incoming[nid]
        branch_blocked = False
        unmet_failure = False
        if in_edges:
            satisfied_any = False
            for edge in in_edges:
                src_id = str(edge["source"])
                src_st = step_status.get(src_id)
                branch = str(edge.get("branch") or "always").lower()
                if src_st != "completed":
                    continue
                if branch == "always":
                    satisfied_any = True
                else:
                    cond_val = ctx["branch_results"].get(src_id)
                    if (branch == "true" and cond_val is True) or (branch == "false" and cond_val is False):
                        satisfied_any = True
            if not satisfied_any:
                failed_up = [str(e["source"]) for e in in_edges if step_status.get(str(e["source"])) in ("failed", "awaiting_approval")]
                unmet_failure = bool(failed_up)
                branch_blocked = True

        if branch_blocked:
            st_val = "skipped"
            steps_out.append({
                "step_key": nid,
                "node_type": ntype,
                "title": label,
                "depends_on": [str(e["source"]) for e in in_edges],
                "status": st_val,
                "attempts": 0,
                "duration_ms": 0.0,
                "output_summary": {"reason": "Upstream dependency incomplete or inactive conditional branch."},
                "error": "Skipped due to unmet or failed dependency." if unmet_failure else None,
            })
            step_status[nid] = st_val
            if unmet_failure and overall_status == "completed":
                overall_status = "failed"
            continue

        t0 = time.perf_counter()
        node_retry_cap = max(0, min(3, int(cfg.get("max_retries", max_retries))))
        attempts_used = 0
        last_err: Optional[str] = None
        out_summary: Dict[str, Any] = {}
        final_st = "completed"

        for attempt in range(node_retry_cap + 1):
            attempts_used = attempt + 1
            if attempt > 0:
                total_retries += 1
            try:
                if simulate_failure_at == nid and (not prev or prev.get("status") != "failed"):
                    raise RuntimeError(f"Simulated node failure at '{nid}' for recovery validation.")

                if ntype == "trigger":
                    trig_t = str(cfg.get("trigger_type") or brief.get("trigger_type") or "manual")
                    out_summary = {"trigger_type": trig_t, "campaign_name": brief.get("campaign_name") or "Visual Workflow Run"}

                elif ntype == "condition":
                    matched = _eval_condition_rule(cfg, ctx)
                    ctx["branch_results"][nid] = matched
                    out_summary = {"field": cfg.get("field"), "result": matched, "branch": "true" if matched else "false"}

                elif ntype == "ai_generation":
                    b_name = ctx["brand_dna"]["brandName"] if ctx["brand_dna"] else "Creator Brand"
                    tone = ctx["brand_dna"]["advisoryGuidance"]["voiceTone"] if ctx["brand_dna"] else "authoritative"
                    copy_res = await generate_structured_copy(
                        topic=str(brief.get("offer") or brief.get("campaign_name") or "Creative Launch"),
                        objective=str(brief.get("objective") or "Engagement"),
                        doc_type=str(cfg.get("doc_type") or "social_caption"),
                        brand_name=b_name,
                        tone=tone,
                        cta=str(brief.get("cta") or "Explore Now"),
                        mode=str(cfg.get("mode") or brief.get("generation_mode") or "deterministic"),
                        allow_deterministic_fallback=bool(cfg.get("allow_deterministic_fallback", True)),
                    )
                    ctx["copy_res"] = copy_res
                    out_summary = {"generation_mode": copy_res["generation_mode"], "title": copy_res["title"]}

                elif ntype == "asset_processing":
                    src_img = cfg.get("source_image_path") or brief.get("source_image_path")
                    if src_img and os.path.isfile(str(src_img)):
                        os.makedirs(output_dir, exist_ok=True)
                        out_img = os.path.join(output_dir, f"asset_proc_{nid[:8]}.png")
                        proc_res = process_image_pipeline(str(src_img), out_img, {
                            "filter_preset": cfg.get("filter_preset") or "none",
                            "aspect_ratio": cfg.get("aspect_ratio") or "keep",
                            "format": "png",
                        })
                        ctx["artifacts"]["processed_image"] = proc_res
                        out_summary = {"processed": True, "width": proc_res["width"], "height": proc_res["height"], "file_path": proc_res["file_path"]}
                    else:
                        out_summary = {"processed": False, "note": "No raster file path attached; skipped pixel processing."}

                elif ntype == "design_generation":
                    templates = {t["templateId"]: t["scene"] for t in get_scene_templates()}
                    tpl_id = str(cfg.get("template_id") or brief.get("template_id") or "tpl_product_launch")
                    base = copy.deepcopy(templates.get(tpl_id, templates["tpl_product_launch"]))
                    base["id"] = f"scn_wf_{uuid.uuid4().hex[:8]}"
                    b_name = ctx["brand_dna"]["brandName"] if ctx["brand_dna"] else "Creator Brand"
                    if ctx["brand_dna"]:
                        base["brandVersionId"] = ctx["brand_dna"]["brandVersionId"]
                    offer_txt = str(brief.get("offer") or brief.get("campaign_name") or "Creator Launch")
                    for lyr in base["layers"]:
                        role = lyr["role"]
                        c = lyr.setdefault("content", {})
                        if role == "kicker":
                            c["text"] = f"{b_name.upper()} · AUTOMATED"
                        elif role == "headline":
                            c["text"] = (ctx["copy_res"]["title"] if ctx["copy_res"] else offer_txt)[:110]
                        elif role == "subtext":
                            c["text"] = str(brief.get("objective") or "Automated workflow deliverable")[:140]
                        elif role == "cta_container":
                            c["text"] = str(brief.get("cta") or "Explore Now")[:24]
                        elif role == "brand_logo":
                            c["assetId"] = None
                    target_ar = str(cfg.get("aspect_ratio") or brief.get("aspect_ratio") or "1:1")
                    reflowed = reflow_scene_graph(
                        base,
                        target_aspect=target_ar,
                        target_format=cfg.get("target_format"),
                        brand_dna_input=ctx["brand_dna"],
                    )
                    ctx["scene"] = reflowed
                    out_summary = {
                        "scene_id": reflowed["id"],
                        "width": reflowed["canvas"]["width"],
                        "height": reflowed["canvas"]["height"],
                        "aspect_ratio": reflowed["canvas"]["aspectRatio"],
                    }

                elif ntype == "brand_validation":
                    if not ctx["scene"]:
                        tpl = copy.deepcopy(get_scene_templates()[0]["scene"])
                        ctx["scene"] = reflow_scene_graph(tpl, target_aspect=str(brief.get("aspect_ratio") or "1:1"), brand_dna_input=ctx["brand_dna"])
                    if cfg.get("auto_fix"):
                        fixed = apply_quality_auto_fixes(ctx["scene"], brand_dna_input=ctx["brand_dna"])
                        ctx["scene"] = fixed["scene"]
                        qg = fixed["after"]
                    else:
                        extra = [ctx["copy_res"]["body"]] if ctx["copy_res"] else None
                        qg = evaluate_scene_quality(ctx["scene"], brand_dna_input=ctx["brand_dna"], extra_text_checks=extra)
                    ctx["scene"]["provenance"]["qualityGateScore"] = qg["score"]
                    ctx["scene"]["provenance"]["contentHash"] = compute_scene_hash(ctx["scene"])
                    ctx["quality_gate"] = qg
                    out_summary = {"score": qg["score"], "passed": qg["passed"], "blocking_count": qg["blocking_count"]}

                elif ntype == "review_approval":
                    qg_ok = bool((ctx.get("quality_gate") or {}).get("passed", True))
                    auto_app = bool(cfg.get("auto_approve_if_passed", True))
                    if nid in approved_set or (auto_app and qg_ok):
                        out_summary = {"approved": True, "mode": "explicit_approval" if nid in approved_set else "auto_policy_passed"}
                    else:
                        final_st = "awaiting_approval"
                        overall_status = "awaiting_approval"
                        out_summary = {"approved": False, "reason": "Awaiting explicit operator/reviewer approval to continue downstream export."}
                        last_err = None
                        break

                elif ntype == "batch_processing":
                    rows = cfg.get("rows") or brief.get("batch_rows") or [{"headline": brief.get("offer") or "Batch Variant 1", "slug": "var-1"}]
                    batch_out = os.path.join(output_dir, f"batch_{nid[:6]}")
                    b_res = execute_batch_generation(
                        batch_name=str(brief.get("campaign_name") or "Workflow Batch"),
                        rows=rows,
                        output_dir=batch_out,
                        aspect_ratio=str(cfg.get("aspect_ratio") or brief.get("aspect_ratio") or "1:1"),
                        brand_dna_input=ctx["brand_dna"],
                    )
                    ctx["batch_result"] = b_res
                    if b_res.get("zip_package"):
                        ctx["artifacts"]["zip"] = b_res["zip_package"]
                    out_summary = {"status": b_res["status"], "succeeded": b_res["succeeded_items"], "failed": b_res["failed_items"]}

                elif ntype == "export":
                    if not ctx["scene"]:
                        tpl = copy.deepcopy(get_scene_templates()[0]["scene"])
                        ctx["scene"] = reflow_scene_graph(tpl, target_aspect=str(brief.get("aspect_ratio") or "1:1"), brand_dna_input=ctx["brand_dna"])
                    os.makedirs(output_dir, exist_ok=True)
                    svg_p = os.path.join(output_dir, "workflow_asset.svg")
                    png_p = os.path.join(output_dir, "workflow_asset.png")
                    zip_p = os.path.join(output_dir, "workflow_deliverable.zip")
                    svg_res = render_scene_to_svg(ctx["scene"], svg_p, brand_dna_input=ctx["brand_dna"])
                    png_res = render_scene_raster(ctx["scene"], png_p, image_format="png", brand_dna_input=ctx["brand_dna"])
                    zip_res = build_creative_zip_package(
                        zip_p,
                        files={"scene.svg": svg_p, "scene.png": png_p},
                        manifest={"campaign_name": brief.get("campaign_name") or "Visual Workflow", "quality_gate": ctx.get("quality_gate")},
                    )
                    ctx["artifacts"].update({"svg": svg_res, "png": png_res, "zip": zip_res})
                    out_summary = {"svg_path": svg_res["file_path"], "png_path": png_res["file_path"], "zip_path": zip_res["file_path"], "zip_size_bytes": zip_res["file_size_bytes"]}

                elif ntype == "notification":
                    note = {
                        "id": f"ntf_{uuid.uuid4().hex[:8]}",
                        "channel": str(cfg.get("channel") or "workspace_inbox"),
                        "message": str(cfg.get("message") or f"Workflow '{brief.get('campaign_name') or ''}' checkpoint reached."),
                        "quality_score": (ctx.get("quality_gate") or {}).get("score"),
                        "sent_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    }
                    ctx["notifications"].append(note)
                    out_summary = note

                last_err = None
                break
            except Exception as exc:
                last_err = str(exc)
                if attempt >= node_retry_cap:
                    final_st = "failed"
                    overall_status = "failed"

        steps_out.append({
            "step_key": nid,
            "node_type": ntype,
            "title": label,
            "depends_on": [str(e["source"]) for e in in_edges],
            "status": final_st,
            "attempts": attempts_used,
            "duration_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "output_summary": out_summary,
            "error": last_err,
        })
        step_status[nid] = final_st

    return {
        "status": overall_status,
        "steps": steps_out,
        "scene": ctx.get("scene"),
        "quality_gate": ctx.get("quality_gate"),
        "artifacts": ctx.get("artifacts", {}),
        "notifications": ctx.get("notifications", []),
        "retry_count": total_retries,
        "graph_snapshot": {"nodes": nodes, "edges": edges},
    }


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
