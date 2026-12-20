"""
Creator Engine — Deterministic SceneGraph Layer & Multi-Page Operations (`engines.reflow.scene_ops`)
Provides group/ungroup, align/distribute (respecting locked layers), scene duplication, and multi-page helpers.
"""

from __future__ import annotations

import copy
import uuid
from typing import Any, Dict, List, Literal, Optional

from engines.reflow.reflow_solver import compute_scene_hash
from engines.reflow.scene_graph import validate_scene_graph

AlignMode = Literal["left", "center", "right", "top", "middle", "bottom", "distribute_h", "distribute_v"]


def group_layers(
    scene_input: Dict[str, Any],
    layer_ids: List[str],
    group_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Group multiple layers under a union bounding-box parent group layer."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    target_set = set(layer_ids)
    selected = [l for l in scene["layers"] if l["id"] in target_set and l["type"] != "group"]
    if len(selected) < 2:
        raise ValueError("Select at least two non-group layers to form a group.")

    min_x = min(l["geometry"]["x"] for l in selected)
    min_y = min(l["geometry"]["y"] for l in selected)
    max_x = max(l["geometry"]["x"] + l["geometry"]["width"] for l in selected)
    max_y = max(l["geometry"]["y"] + l["geometry"]["height"] for l in selected)
    min_z = min(l["geometry"].get("zIndex", 0) for l in selected)

    gid = group_id or f"grp_{uuid.uuid4().hex[:8]}"
    group_layer = {
        "id": gid,
        "type": "group",
        "role": "decorative",
        "priority": 1,
        "visible": True,
        "locked": False,
        "parentId": None,
        "geometry": {
            "x": round(min_x, 1),
            "y": round(min_y, 1),
            "width": round(max(1.0, max_x - min_x), 1),
            "height": round(max(1.0, max_y - min_y), 1),
            "rotation": 0.0,
            "scaleX": 1.0,
            "scaleY": 1.0,
            "opacity": 1.0,
            "zIndex": max(0, min_z),
        },
        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
        "style": {},
        "content": {},
    }

    for lyr in scene["layers"]:
        if lyr["id"] in target_set:
            lyr["parentId"] = gid

    scene["layers"].insert(0, group_layer)
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def ungroup_layer(scene_input: Dict[str, Any], group_id: str) -> Dict[str, Any]:
    """Detach child layers from a group and remove the group container."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    found = False
    kept_layers: List[Dict[str, Any]] = []
    for lyr in scene["layers"]:
        if lyr["id"] == group_id:
            if lyr["type"] != "group":
                raise ValueError(f"Layer '{group_id}' is not a group layer.")
            found = True
            continue
        if lyr.get("parentId") == group_id:
            lyr["parentId"] = None
        kept_layers.append(lyr)

    if not found:
        raise ValueError(f"Group layer '{group_id}' not found.")

    scene["layers"] = kept_layers
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def align_layers(
    scene_input: Dict[str, Any],
    layer_ids: List[str],
    mode: AlignMode,
) -> Dict[str, Any]:
    """Align or distribute unlocked layers relative to canvas (single selection) or selection bounds."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    target_set = set(layer_ids)
    candidates = [l for l in scene["layers"] if l["id"] in target_set and not l.get("locked", False)]
    if not candidates:
        raise ValueError("No unlocked matching layers found to align.")

    canvas_w = float(scene["canvas"]["width"])
    canvas_h = float(scene["canvas"]["height"])

    if len(candidates) == 1:
        ref_x1, ref_y1, ref_x2, ref_y2 = 0.0, 0.0, canvas_w, canvas_h
    else:
        ref_x1 = min(l["geometry"]["x"] for l in candidates)
        ref_y1 = min(l["geometry"]["y"] for l in candidates)
        ref_x2 = max(l["geometry"]["x"] + l["geometry"]["width"] for l in candidates)
        ref_y2 = max(l["geometry"]["y"] + l["geometry"]["height"] for l in candidates)

    if mode == "left":
        for l in candidates:
            l["geometry"]["x"] = round(ref_x1, 1)
    elif mode == "center":
        mid_x = (ref_x1 + ref_x2) / 2.0
        for l in candidates:
            l["geometry"]["x"] = round(mid_x - l["geometry"]["width"] / 2.0, 1)
    elif mode == "right":
        for l in candidates:
            l["geometry"]["x"] = round(ref_x2 - l["geometry"]["width"], 1)
    elif mode == "top":
        for l in candidates:
            l["geometry"]["y"] = round(ref_y1, 1)
    elif mode == "middle":
        mid_y = (ref_y1 + ref_y2) / 2.0
        for l in candidates:
            l["geometry"]["y"] = round(mid_y - l["geometry"]["height"] / 2.0, 1)
    elif mode == "bottom":
        for l in candidates:
            l["geometry"]["y"] = round(ref_y2 - l["geometry"]["height"], 1)
    elif mode == "distribute_h" and len(candidates) >= 3:
        ordered = sorted(candidates, key=lambda l: l["geometry"]["x"])
        total_w = sum(l["geometry"]["width"] for l in ordered)
        span = ref_x2 - ref_x1
        gap = (span - total_w) / (len(ordered) - 1)
        cursor = ref_x1
        for l in ordered:
            l["geometry"]["x"] = round(cursor, 1)
            cursor += l["geometry"]["width"] + gap
    elif mode == "distribute_v" and len(candidates) >= 3:
        ordered = sorted(candidates, key=lambda l: l["geometry"]["y"])
        total_h = sum(l["geometry"]["height"] for l in ordered)
        span = ref_y2 - ref_y1
        gap = (span - total_h) / (len(ordered) - 1)
        cursor = ref_y1
        for l in ordered:
            l["geometry"]["y"] = round(cursor, 1)
            cursor += l["geometry"]["height"] + gap

    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def duplicate_scene(scene_input: Dict[str, Any], new_id: Optional[str] = None) -> Dict[str, Any]:
    """Deep-clone a validated SceneGraph with a fresh scene id and recalculated content hash."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    scene["id"] = new_id or f"scn_{uuid.uuid4().hex[:10]}"
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def add_scene_page(
    scene_input: Dict[str, Any],
    page_name: str,
    copy_active_layers: bool = True,
) -> Dict[str, Any]:
    """Append a page slide to a multi-page SceneGraph while keeping primary layers intact."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    pages = scene.get("pages") or []
    if not pages:
        pages.append({"id": "page_01", "name": "Page 1", "layers": copy.deepcopy(scene["layers"])})
    new_idx = len(pages) + 1
    new_layers = copy.deepcopy(scene["layers"]) if copy_active_layers else [copy.deepcopy(scene["layers"][0])]
    pages.append({"id": f"page_{new_idx:02d}", "name": page_name.strip() or f"Page {new_idx}", "layers": new_layers})
    scene["pages"] = pages
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def reorder_layer_z(
    scene_input: Dict[str, Any],
    layer_id: str,
    direction: Literal["front", "back", "forward", "backward"],
) -> Dict[str, Any]:
    """Adjust zIndex layer stacking order deterministically across front/back/forward/backward."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    ordered = sorted(scene["layers"], key=lambda l: l["geometry"].get("zIndex", 0))
    idx = next((i for i, l in enumerate(ordered) if l["id"] == layer_id), None)
    if idx is None:
        raise ValueError(f"Layer '{layer_id}' not found.")

    item = ordered.pop(idx)
    if direction == "front":
        ordered.append(item)
    elif direction == "back":
        ordered.insert(0, item)
    elif direction == "forward":
        ordered.insert(min(len(ordered), idx + 1), item)
    elif direction == "backward":
        ordered.insert(max(0, idx - 1), item)
    else:
        raise ValueError(f"Unsupported z-order direction '{direction}'")

    for z_idx, lyr in enumerate(ordered):
        lyr["geometry"]["zIndex"] = z_idx
    scene["layers"] = ordered
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def update_scene_page(
    scene_input: Dict[str, Any],
    page_id: str,
    name: Optional[str] = None,
    notes: Optional[str] = None,
    layers: Optional[List[Dict[str, Any]]] = None,
    sync_primary: bool = False,
) -> Dict[str, Any]:
    """Update a SceneGraph page name, speaker notes, or layers, optionally activating it on primary canvas."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    pages = scene.get("pages") or [
        {"id": "page_01", "name": "Page 1", "layers": copy.deepcopy(scene["layers"])}
    ]
    found = False
    for pg in pages:
        if pg["id"] == page_id:
            if name is not None and name.strip():
                pg["name"] = name.strip()
            if notes is not None:
                pg["notes"] = notes
            if layers is not None and len(layers) > 0:
                pg["layers"] = copy.deepcopy(layers)
            if sync_primary:
                scene["layers"] = copy.deepcopy(pg["layers"])
            found = True
            break
    if not found:
        raise ValueError(f"Page '{page_id}' not found.")
    scene["pages"] = pages
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def delete_scene_page(scene_input: Dict[str, Any], page_id: str) -> Dict[str, Any]:
    """Delete a page from a multi-page SceneGraph while preserving at least one page."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    pages = scene.get("pages") or []
    if len(pages) <= 1:
        raise ValueError("Cannot delete the last remaining page.")
    kept = [pg for pg in pages if pg["id"] != page_id]
    if len(kept) == len(pages):
        raise ValueError(f"Page '{page_id}' not found.")
    scene["pages"] = kept
    scene["layers"] = copy.deepcopy(kept[0]["layers"])
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def reorder_scene_pages(scene_input: Dict[str, Any], page_ids: List[str]) -> Dict[str, Any]:
    """Reorder SceneGraph pages according to ordered page_ids."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    pages = scene.get("pages") or []
    by_id = {pg["id"]: pg for pg in pages}
    reordered = [by_id[pid] for pid in page_ids if pid in by_id]
    for pg in pages:
        if pg["id"] not in page_ids:
            reordered.append(pg)
    if reordered:
        scene["pages"] = reordered
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def apply_boolean_op_to_scene(
    scene_input: Dict[str, Any],
    layer_ids: List[str],
    op: Literal["union", "subtract", "intersect", "exclude"],
) -> Dict[str, Any]:
    """Combine two vector/shape layers using boolean geometry and insert resulting path layer."""
    from engines.reflow.vector_ops import boolean_combine_layers

    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    lookup = {l["id"]: l for l in scene["layers"]}
    selected = [lookup[lid] for lid in layer_ids if lid in lookup and lookup[lid]["type"] != "group"]
    if len(selected) < 2:
        raise ValueError("Select at least two non-group shape/path layers for boolean operation.")

    merged = boolean_combine_layers(selected[0], selected[1], op)
    for extra in selected[2:]:
        merged = boolean_combine_layers(merged, extra, op)
    scene["layers"].append(merged)
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()


def recolor_scene_layers(
    scene_input: Dict[str, Any],
    color_map: Dict[str, str],
) -> Dict[str, Any]:
    """Swap exact fill/stroke hex colors across all layers (vector recoloring)."""
    scene = copy.deepcopy(validate_scene_graph(scene_input).model_dump())
    norm_map = {k.strip().upper(): v.strip().upper() for k, v in color_map.items() if k and v}
    def _apply_list(layers: List[Dict[str, Any]]) -> None:
        for lyr in layers:
            st = lyr.setdefault("style", {})
            for prop in ("fill", "stroke"):
                val = st.get(prop)
                if isinstance(val, str) and val.strip().upper() in norm_map:
                    st[prop] = norm_map[val.strip().upper()]
    _apply_list(scene["layers"])
    for pg in scene.get("pages") or []:
        _apply_list(pg.get("layers") or [])
    scene["provenance"]["contentHash"] = compute_scene_hash(scene)
    return validate_scene_graph(scene).model_dump()
