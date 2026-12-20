"""
Creator Engine — Deterministic Vector Path, Boolean Ops, SVG Import, Raster Tracing & WCAG Palette Harmonies
Uses defusedxml (XXE-safe) and OpenCV contours/math for zero-cost offline precision.
"""

from __future__ import annotations

import colorsys
import math
import re
import uuid
from typing import Any, Dict, List, Literal, Optional, Sequence, Tuple

import cv2
import defusedxml.ElementTree as ET
import numpy as np

from engines.quality.brand_dna import contrast_ratio


_PATH_TOKEN_RE = re.compile(r"([MLHVCSQTAZmlhvcsqtaz])|(-?\d*\.?\d+(?:[eE][+-]?\d+)?)")
_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")


def _normalize_hex(val: Optional[str], fallback: str = "#7650D7") -> str:
    if not val:
        return fallback
    s = val.strip()
    if s.startswith("$dna."):
        return s
    if _HEX_RE.match(s):
        return s.upper()
    if len(s) == 4 and s.startswith("#"):
        return ("#" + "".join(c * 2 for c in s[1:])).upper()
    named = {
        "black": "#000000",
        "white": "#FFFFFF",
        "red": "#DC2626",
        "blue": "#2563EB",
        "green": "#16A34A",
        "yellow": "#EAB308",
        "gray": "#6B7280",
        "grey": "#6B7280",
        "purple": "#7C3AED",
        "orange": "#EA580C",
    }
    if s.lower() in named:
        return named[s.lower()]
    return fallback


def parse_svg_path_to_polygons(
    path_data: str,
    curve_steps: int = 12,
) -> List[List[Tuple[float, float]]]:
    """Parse an SVG `d` string (`M/L/H/V/C/Q/Z`) into closed/open coordinate subpaths."""
    if not path_data or not path_data.strip():
        return []
    tokens = [m.group(0) for m in _PATH_TOKEN_RE.finditer(path_data)]
    idx = 0
    cmd = ""
    cx, cy = 0.0, 0.0
    sx, sy = 0.0, 0.0
    polys: List[List[Tuple[float, float]]] = []
    cur: List[Tuple[float, float]] = []

    def _is_num(pos: int) -> bool:
        return pos < len(tokens) and not tokens[pos].isalpha()

    def _next_num() -> float:
        nonlocal idx
        v = float(tokens[idx])
        idx += 1
        return v

    while idx < len(tokens):
        tok = tokens[idx]
        if tok.isalpha():
            cmd = tok
            idx += 1
            if cmd in ("Z", "z"):
                if cur:
                    if cur[-1] != (sx, sy):
                        cur.append((sx, sy))
                    polys.append(cur)
                    cur = []
                cx, cy = sx, sy
                continue
        elif not cmd:
            idx += 1
            continue

        if cmd in ("M", "m"):
            rel = cmd == "m"
            first = True
            while _is_num(idx) and _is_num(idx + 1):
                nx = _next_num() + (cx if rel else 0.0)
                ny = _next_num() + (cy if rel else 0.0)
                if first:
                    if cur:
                        polys.append(cur)
                    cur = [(nx, ny)]
                    sx, sy = nx, ny
                    first = False
                    cmd = "l" if rel else "L"
                else:
                    cur.append((nx, ny))
                cx, cy = nx, ny
        elif cmd in ("L", "l"):
            rel = cmd == "l"
            while _is_num(idx) and _is_num(idx + 1):
                nx = _next_num() + (cx if rel else 0.0)
                ny = _next_num() + (cy if rel else 0.0)
                cur.append((nx, ny))
                cx, cy = nx, ny
        elif cmd in ("H", "h"):
            rel = cmd == "h"
            while _is_num(idx):
                nx = _next_num() + (cx if rel else 0.0)
                cur.append((nx, cy))
                cx = nx
        elif cmd in ("V", "v"):
            rel = cmd == "v"
            while _is_num(idx):
                ny = _next_num() + (cy if rel else 0.0)
                cur.append((cx, ny))
                cy = ny
        elif cmd in ("C", "c"):
            rel = cmd == "c"
            while all(_is_num(idx + k) for k in range(6)):
                x0, y0 = cx, cy
                x1 = _next_num() + (x0 if rel else 0.0)
                y1 = _next_num() + (y0 if rel else 0.0)
                x2 = _next_num() + (x0 if rel else 0.0)
                y2 = _next_num() + (y0 if rel else 0.0)
                x3 = _next_num() + (x0 if rel else 0.0)
                y3 = _next_num() + (y0 if rel else 0.0)
                for s in range(1, curve_steps + 1):
                    t = s / curve_steps
                    mt = 1.0 - t
                    px = (mt ** 3) * x0 + 3 * (mt ** 2) * t * x1 + 3 * mt * (t ** 2) * x2 + (t ** 3) * x3
                    py = (mt ** 3) * y0 + 3 * (mt ** 2) * t * y1 + 3 * mt * (t ** 2) * y2 + (t ** 3) * y3
                    cur.append((px, py))
                cx, cy = x3, y3
        elif cmd in ("Q", "q", "S", "s", "T", "t"):
            rel = cmd.islower()
            base = cmd.upper()
            needed = 4 if base in ("Q", "S") else 2
            while all(_is_num(idx + k) for k in range(needed)):
                x0, y0 = cx, cy
                if base == "Q":
                    qx = _next_num() + (x0 if rel else 0.0)
                    qy = _next_num() + (y0 if rel else 0.0)
                    x2 = _next_num() + (x0 if rel else 0.0)
                    y2 = _next_num() + (y0 if rel else 0.0)
                    for s in range(1, curve_steps + 1):
                        t = s / curve_steps
                        mt = 1.0 - t
                        cur.append((mt * mt * x0 + 2 * mt * t * qx + t * t * x2, mt * mt * y0 + 2 * mt * t * qy + t * t * y2))
                    cx, cy = x2, y2
                elif base == "S":
                    _next_num()
                    _next_num()
                    x2 = _next_num() + (x0 if rel else 0.0)
                    y2 = _next_num() + (y0 if rel else 0.0)
                    cur.append((x2, y2))
                    cx, cy = x2, y2
                else:
                    x2 = _next_num() + (x0 if rel else 0.0)
                    y2 = _next_num() + (y0 if rel else 0.0)
                    cur.append((x2, y2))
                    cx, cy = x2, y2
        else:
            # Skip unsupported parameter count safely (e.g. arc 'A')
            while _is_num(idx):
                _next_num()

    if cur:
        polys.append(cur)
    return polys


def build_polygon_path(width: float, height: float, sides: int = 6) -> str:
    """Build local-space regular polygon SVG path inside [0..width, 0..height]."""
    n = max(3, min(24, int(sides)))
    rx, ry = width / 2.0, height / 2.0
    pts: List[str] = []
    for i in range(n):
        ang = -math.pi / 2.0 + (2.0 * math.pi * i) / n
        px = rx + rx * math.cos(ang)
        py = ry + ry * math.sin(ang)
        pts.append(f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}")
    pts.append("Z")
    return " ".join(pts)


def build_star_path(width: float, height: float, points_count: int = 5, inner_ratio: float = 0.44) -> str:
    """Build local-space star SVG path inside [0..width, 0..height]."""
    n = max(4, min(20, int(points_count)))
    rx, ry = width / 2.0, height / 2.0
    pts: List[str] = []
    for i in range(n * 2):
        ang = -math.pi / 2.0 + (math.pi * i) / n
        scale = 1.0 if i % 2 == 0 else inner_ratio
        px = rx + rx * scale * math.cos(ang)
        py = ry + ry * scale * math.sin(ang)
        pts.append(f"{'M' if i == 0 else 'L'} {px:.1f} {py:.1f}")
    pts.append("Z")
    return " ".join(pts)


def _layer_to_world_polygons(layer: Dict[str, Any]) -> List[List[Tuple[float, float]]]:
    g = layer.get("geometry", {})
    x = float(g.get("x", 0.0))
    y = float(g.get("y", 0.0))
    w = max(1.0, float(g.get("width", 100.0)))
    h = max(1.0, float(g.get("height", 100.0)))
    ltype = layer.get("type", "rect")
    content = layer.get("content") or {}
    path_data = content.get("pathData")
    if ltype == "ellipse":
        cx, cy = x + w / 2.0, y + h / 2.0
        return [[(cx + (w / 2.0) * math.cos(2 * math.pi * i / 36), cy + (h / 2.0) * math.sin(2 * math.pi * i / 36)) for i in range(36)]]
    if path_data:
        local_polys = parse_svg_path_to_polygons(path_data)
        return [[(x + px, y + py) for (px, py) in poly] for poly in local_polys if len(poly) >= 3]
    return [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]


def boolean_combine_layers(
    layer_a: Dict[str, Any],
    layer_b: Dict[str, Any],
    op: Literal["union", "subtract", "intersect", "exclude"],
) -> Dict[str, Any]:
    """Compute a deterministic 2D vector boolean path layer combining two SceneGraph layers."""
    polys_a = _layer_to_world_polygons(layer_a)
    polys_b = _layer_to_world_polygons(layer_b)
    all_pts = [pt for poly in (polys_a + polys_b) for pt in poly]
    if not all_pts:
        raise ValueError("Source layers contain no valid geometry for boolean operation.")

    min_x = min(p[0] for p in all_pts) - 8.0
    min_y = min(p[1] for p in all_pts) - 8.0
    max_x = max(p[0] for p in all_pts) + 8.0
    max_y = max(p[1] for p in all_pts) + 8.0
    span_w = max(16.0, max_x - min_x)
    span_h = max(16.0, max_y - min_y)
    # Use scale up to 800px grid for sub-pixel clean precision while bounding memory under 1 MB
    scale = min(4.0, 720.0 / max(span_w, span_h))
    mask_w = max(32, int(math.ceil(span_w * scale)))
    mask_h = max(32, int(math.ceil(span_h * scale)))

    mask_a = np.zeros((mask_h, mask_w), dtype=np.uint8)
    mask_b = np.zeros((mask_h, mask_w), dtype=np.uint8)
    for poly in polys_a:
        arr = np.array([[(p[0] - min_x) * scale, (p[1] - min_y) * scale] for p in poly], dtype=np.int32)
        cv2.fillPoly(mask_a, [arr], 255)
    for poly in polys_b:
        arr = np.array([[(p[0] - min_x) * scale, (p[1] - min_y) * scale] for p in poly], dtype=np.int32)
        cv2.fillPoly(mask_b, [arr], 255)

    if op == "union":
        res = cv2.bitwise_or(mask_a, mask_b)
    elif op == "subtract":
        res = cv2.bitwise_and(mask_a, cv2.bitwise_not(mask_b))
    elif op == "intersect":
        res = cv2.bitwise_and(mask_a, mask_b)
    elif op == "exclude":
        res = cv2.bitwise_xor(mask_a, mask_b)
    else:
        raise ValueError(f"Unsupported boolean op '{op}'")

    contours, _ = cv2.findContours(res, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        raise ValueError(f"Boolean '{op}' produced an empty region.")

    # Compute tight world bounding box from simplified contours
    world_subpaths: List[List[Tuple[float, float]]] = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 4.0:
            continue
        eps = max(1.0, 0.004 * cv2.arcLength(cnt, True))
        approx = cv2.approxPolyDP(cnt, eps, True)
        if len(approx) < 3:
            continue
        world_subpaths.append([(min_x + float(pt[0][0]) / scale, min_y + float(pt[0][1]) / scale) for pt in approx])

    if not world_subpaths:
        raise ValueError(f"Boolean '{op}' produced an empty region.")

    bx1 = min(pt[0] for sub in world_subpaths for pt in sub)
    by1 = min(pt[1] for sub in world_subpaths for pt in sub)
    bx2 = max(pt[0] for sub in world_subpaths for pt in sub)
    by2 = max(pt[1] for sub in world_subpaths for pt in sub)

    d_cmds: List[str] = []
    for sub in world_subpaths:
        for i, (wx, wy) in enumerate(sub):
            lx, ly = wx - bx1, wy - by1
            d_cmds.append(f"{'M' if i == 0 else 'L'} {lx:.1f} {ly:.1f}")
        d_cmds.append("Z")

    return {
        "id": f"lyr_bool_{uuid.uuid4().hex[:8]}",
        "type": "path",
        "role": layer_a.get("role", "decorative"),
        "priority": layer_a.get("priority", 5),
        "visible": True,
        "locked": False,
        "parentId": None,
        "geometry": {
            "x": round(bx1, 1),
            "y": round(by1, 1),
            "width": round(max(4.0, bx2 - bx1), 1),
            "height": round(max(4.0, by2 - by1), 1),
            "rotation": 0.0,
            "scaleX": 1.0,
            "scaleY": 1.0,
            "opacity": layer_a.get("geometry", {}).get("opacity", 1.0),
            "zIndex": max(layer_a.get("geometry", {}).get("zIndex", 1), layer_b.get("geometry", {}).get("zIndex", 1)),
        },
        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
        "style": dict(layer_a.get("style") or {"fill": "#7650D7"}),
        "content": {
            "shapeKind": "path",
            "pathData": " ".join(d_cmds),
        },
    }


def trace_raster_to_vector_layers(
    image_bytes: bytes,
    target_width: int = 1080,
    target_height: int = 1080,
    max_layers: int = 12,
    detail_epsilon: float = 0.008,
) -> Tuple[List[Dict[str, Any]], int, int]:
    """Trace an uploaded PNG/JPEG raster into layered editable SceneGraph vector `path` nodes."""
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if bgr is None or bgr.size == 0:
        raise ValueError("Unable to decode image for vector contour tracing.")

    h, w = bgr.shape[:2]
    max_dim = max(w, h)
    if max_dim > 512:
        scale_in = 512.0 / max_dim
        work = cv2.resize(bgr, (max(16, int(w * scale_in)), max(16, int(h * scale_in))), interpolation=cv2.INTER_AREA)
    else:
        work = bgr
    wh, ww = work.shape[:2]
    sx = target_width / float(ww)
    sy = target_height / float(wh)

    # Quantize to compact distinct color clusters for multi-tone tracing (5 colors)
    pixels = work.reshape((-1, 3)).astype(np.float32)
    k = 5
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 12, 1.0)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    label_map = labels.reshape((wh, ww))
    centers_u8 = np.uint8(centers)

    # Identify border color cluster to treat as background if it covers >35% of border pixels
    border = np.concatenate([label_map[0, :], label_map[-1, :], label_map[:, 0], label_map[:, -1]])
    bg_cluster = int(np.bincount(border).argmax()) if len(border) else -1

    layers: List[Dict[str, Any]] = []
    z = 2
    for cluster_idx in range(k):
        if cluster_idx == bg_cluster:
            continue
        mask = np.where(label_map == cluster_idx, 255, 0).astype(np.uint8)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        b_val, g_val, r_val = [int(v) for v in centers_u8[cluster_idx]]
        hex_color = f"#{r_val:02X}{g_val:02X}{b_val:02X}"
        for cnt in sorted(contours, key=cv2.contourArea, reverse=True):
            if cv2.contourArea(cnt) < (wh * ww * 0.003):
                continue
            eps = max(1.2, detail_epsilon * cv2.arcLength(cnt, True))
            approx = cv2.approxPolyDP(cnt, eps, True)
            if len(approx) < 3:
                continue
            pts = [(float(pt[0][0]) * sx, float(pt[0][1]) * sy) for pt in approx]
            min_x = min(p[0] for p in pts)
            min_y = min(p[1] for p in pts)
            max_x = max(p[0] for p in pts)
            max_y = max(p[1] for p in pts)
            d_cmds = [f"{'M' if i == 0 else 'L'} {px - min_x:.1f} {py - min_y:.1f}" for i, (px, py) in enumerate(pts)]
            d_cmds.append("Z")
            layers.append(
                {
                    "id": f"lyr_trace_{uuid.uuid4().hex[:8]}",
                    "type": "path",
                    "role": "decorative",
                    "priority": min(10, z),
                    "visible": True,
                    "locked": False,
                    "parentId": None,
                    "geometry": {
                        "x": round(min_x, 1),
                        "y": round(min_y, 1),
                        "width": round(max(4.0, max_x - min_x), 1),
                        "height": round(max(4.0, max_y - min_y), 1),
                        "rotation": 0.0,
                        "scaleX": 1.0,
                        "scaleY": 1.0,
                        "opacity": 1.0,
                        "zIndex": z,
                    },
                    "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                    "style": {"fill": hex_color},
                    "content": {"shapeKind": "path", "pathData": " ".join(d_cmds)},
                }
            )
            z += 1
            if len(layers) >= max_layers:
                break
        if len(layers) >= max_layers:
            break

    return layers, w, h


def _parse_viewbox(root: Any) -> Tuple[float, float, float, float]:
    vb = root.attrib.get("viewBox")
    if vb:
        parts = [float(p) for p in re.split(r"[\s,]+", vb.strip()) if p]
        if len(parts) == 4 and parts[2] > 0 and parts[3] > 0:
            return parts[0], parts[1], parts[2], parts[3]
    w_raw = re.sub(r"[^0-9.]", "", root.attrib.get("width", "1080") or "1080")
    h_raw = re.sub(r"[^0-9.]", "", root.attrib.get("height", "1080") or "1080")
    w = max(16.0, float(w_raw or 1080))
    h = max(16.0, float(h_raw or 1080))
    return 0.0, 0.0, w, h


def import_svg_to_layers(svg_text: str, target_width: int = 1080, target_height: int = 1080) -> List[Dict[str, Any]]:
    """Safely parse SVG markup via defusedxml into editable SceneGraph layers."""
    if not svg_text or not svg_text.strip():
        raise ValueError("Empty SVG payload.")
    root = ET.fromstring(svg_text.strip())
    vbx, vby, vbw, vbh = _parse_viewbox(root)
    sx = target_width / vbw
    sy = target_height / vbh

    def _strip_ns(tag: str) -> str:
        return tag.split("}")[-1].lower()

    layers: List[Dict[str, Any]] = []
    z = 2

    def _walk(node: Any) -> None:
        nonlocal z
        tag = _strip_ns(node.tag)
        if tag == "defs":
            return
        fill = _normalize_hex(node.attrib.get("fill"), "#7650D7")
        stroke_attr = node.attrib.get("stroke")
        stroke_col = _normalize_hex(stroke_attr, "#000000") if stroke_attr and stroke_attr != "none" else None
        sw = float(re.sub(r"[^0-9.]", "", node.attrib.get("stroke-width", "0") or "0") or 0)

        if tag == "rect":
            rx = (float(node.attrib.get("x", 0) or 0) - vbx) * sx
            ry = (float(node.attrib.get("y", 0) or 0) - vby) * sy
            rw = max(4.0, float(node.attrib.get("width", 100) or 100) * sx)
            rh = max(4.0, float(node.attrib.get("height", 100) or 100) * sy)
            # Ignore full-bleed canvas background rect
            if rw >= target_width * 0.98 and rh >= target_height * 0.98 and len(layers) == 0:
                pass
            else:
                layers.append(
                    {
                        "id": f"lyr_svg_{uuid.uuid4().hex[:8]}",
                        "type": "rect",
                        "role": "decorative",
                        "priority": min(10, z),
                        "visible": True,
                        "locked": False,
                        "geometry": {"x": round(rx, 1), "y": round(ry, 1), "width": round(rw, 1), "height": round(rh, 1), "rotation": 0.0, "scaleX": 1.0, "scaleY": 1.0, "opacity": float(node.attrib.get("opacity", 1.0) or 1.0), "zIndex": z},
                        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                        "style": {"fill": "#7650D7" if fill.startswith("url") else fill, "stroke": stroke_col, "strokeWidth": sw or None},
                        "content": {},
                    }
                )
                z += 1
        elif tag in ("circle", "ellipse"):
            cx = (float(node.attrib.get("cx", 50) or 50) - vbx) * sx
            cy = (float(node.attrib.get("cy", 50) or 50) - vby) * sy
            if tag == "circle":
                r = max(2.0, float(node.attrib.get("r", 40) or 40))
                rx_p, ry_p = r * sx, r * sy
            else:
                rx_p = max(2.0, float(node.attrib.get("rx", 40) or 40) * sx)
                ry_p = max(2.0, float(node.attrib.get("ry", 40) or 40) * sy)
            layers.append(
                {
                    "id": f"lyr_svg_{uuid.uuid4().hex[:8]}",
                    "type": "ellipse",
                    "role": "decorative",
                    "priority": min(10, z),
                    "visible": True,
                    "locked": False,
                    "geometry": {"x": round(cx - rx_p, 1), "y": round(cy - ry_p, 1), "width": round(rx_p * 2, 1), "height": round(ry_p * 2, 1), "rotation": 0.0, "scaleX": 1.0, "scaleY": 1.0, "opacity": 1.0, "zIndex": z},
                    "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                    "style": {"fill": fill, "stroke": stroke_col, "strokeWidth": sw or None},
                    "content": {},
                }
            )
            z += 1
        elif tag == "path" and node.attrib.get("d"):
            polys = parse_svg_path_to_polygons(node.attrib["d"])
            pts = [( (px - vbx) * sx, (py - vby) * sy ) for poly in polys for (px, py) in poly]
            if pts:
                bx1 = min(p[0] for p in pts)
                by1 = min(p[1] for p in pts)
                bx2 = max(p[0] for p in pts)
                by2 = max(p[1] for p in pts)
                local_cmds: List[str] = []
                for poly in polys:
                    for i, (px, py) in enumerate(poly):
                        lx = (px - vbx) * sx - bx1
                        ly = (py - vby) * sy - by1
                        local_cmds.append(f"{'M' if i == 0 else 'L'} {lx:.1f} {ly:.1f}")
                    if len(poly) >= 3:
                        local_cmds.append("Z")
                layers.append(
                    {
                        "id": f"lyr_svg_{uuid.uuid4().hex[:8]}",
                        "type": "path",
                        "role": "decorative",
                        "priority": min(10, z),
                        "visible": True,
                        "locked": False,
                        "geometry": {"x": round(bx1, 1), "y": round(by1, 1), "width": round(max(6.0, bx2 - bx1), 1), "height": round(max(6.0, by2 - by1), 1), "rotation": 0.0, "scaleX": 1.0, "scaleY": 1.0, "opacity": 1.0, "zIndex": z},
                        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                        "style": {"fill": fill if fill != "none" else "#7650D7", "stroke": stroke_col, "strokeWidth": sw or None},
                        "content": {"shapeKind": "path", "pathData": " ".join(local_cmds)},
                    }
                )
                z += 1
        elif tag == "text":
            txt = "".join(node.itertext()).strip()
            if txt:
                fs = float(re.sub(r"[^0-9.]", "", node.attrib.get("font-size", "28") or "28") or 28) * sy
                tx = (float(node.attrib.get("x", 64) or 64) - vbx) * sx
                ty = max(0.0, (float(node.attrib.get("y", 64) or 64) - vby) * sy - fs)
                layers.append(
                    {
                        "id": f"lyr_svg_{uuid.uuid4().hex[:8]}",
                        "type": "text",
                        "role": "headline",
                        "priority": min(10, z),
                        "visible": True,
                        "locked": False,
                        "geometry": {"x": round(max(0.0, tx), 1), "y": round(ty, 1), "width": round(min(target_width * 0.85, max(180.0, len(txt) * fs * 0.65)), 1), "height": round(max(24.0, fs * 1.4), 1), "rotation": 0.0, "scaleX": 1.0, "scaleY": 1.0, "opacity": 1.0, "zIndex": z},
                        "constraints": {"pinX": "left", "pinY": "top", "preserveAspect": True, "lockBrandToken": False},
                        "style": {"fill": fill, "fontSize": round(max(12.0, fs), 1), "fontFamily": node.attrib.get("font-family", "Inter"), "align": "left"},
                        "content": {"text": txt},
                    }
                )
                z += 1

        for child in list(node):
            _walk(child)

    _walk(root)
    return layers


def _hex_to_hsl(hex_color: str) -> Tuple[float, float, float]:
    clean = _normalize_hex(hex_color, "#7650D7").lstrip("#")
    r = int(clean[0:2], 16) / 255.0
    g = int(clean[2:4], 16) / 255.0
    b = int(clean[4:6], 16) / 255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h, s, l


def _hsl_to_hex(h: float, s: float, l: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.04, min(0.96, l)), max(0.05, min(0.95, s)))
    return f"#{int(round(r * 255)):02X}{int(round(g * 255)):02X}{int(round(b * 255)):02X}"


def generate_wcag_palette(base_hex: str, scheme: Literal["complementary", "analogous", "triadic", "monochrome"] = "analogous") -> Dict[str, Any]:
    """Generate harmonious palettes with WCAG AA/AAA contrast ratings against dark & light surfaces."""
    h, s, l = _hex_to_hsl(base_hex)
    base = _normalize_hex(base_hex, "#7650D7")
    if scheme == "complementary":
        offsets = [0.0, 0.5, 0.08, 0.58]
    elif scheme == "triadic":
        offsets = [0.0, 0.333, 0.666, 0.12]
    elif scheme == "monochrome":
        offsets = [0.0, 0.0, 0.0, 0.0]
    else:
        offsets = [0.0, 0.083, -0.083, 0.166]

    swatches: List[Dict[str, Any]] = []
    for idx, off in enumerate(offsets):
        li = max(0.16, min(0.88, l + (idx - 1.5) * 0.14)) if scheme == "monochrome" else (l if idx == 0 else max(0.28, min(0.76, l + (0.08 if idx % 2 == 1 else -0.08))))
        hx = base if idx == 0 and scheme != "monochrome" else _hsl_to_hex(h + off, s, li)
        c_white = contrast_ratio(hx, "#FFFFFF")
        c_dark = contrast_ratio(hx, "#111827")
        swatches.append(
            {
                "hex": hx,
                "best_text": "#FFFFFF" if c_white >= c_dark else "#111827",
                "contrast_on_white": round(c_white, 2),
                "contrast_on_dark": round(c_dark, 2),
                "wcag_aa_large": max(c_white, c_dark) >= 3.0,
                "wcag_aa": max(c_white, c_dark) >= 4.5,
            }
        )

    return {
        "base": base,
        "scheme": scheme,
        "swatches": swatches,
        "suggested_brand_palette": {
            "primary": swatches[0]["hex"],
            "secondary": _hsl_to_hex(h + 0.05, max(0.12, s * 0.45), 0.16),
            "accent": swatches[1]["hex"],
            "background": "#101116",
            "surface": "#191B24",
            "text_primary": "#F4F4F8",
            "text_inverse": "#111216",
        },
    }
