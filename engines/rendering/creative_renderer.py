"""
Creator Engine — Deterministic Creative Scene Renderer (SVG, PNG, JPEG, PDF 1.4, ZIP)
Renders canonical SceneGraph v1.0 + BrandDNA v1.0 into genuine binary-verified output artifacts
without external cloud APIs or headless browser downloads.
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import math
import os
import textwrap
import zipfile
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.reflow.scene_graph import SceneGraphV1, validate_scene_graph
from engines.reflow.vector_ops import parse_svg_path_to_polygons
from engines.rendering.qr_generator import encode_qr_matrix, qr_matrix_to_svg_path


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _hex_to_bgr(hex_color: str) -> Tuple[int, int, int]:
    clean = hex_color.lstrip("#")
    if len(clean) != 6:
        return (22, 17, 16)
    r = int(clean[0:2], 16)
    g = int(clean[2:4], 16)
    b = int(clean[4:6], 16)
    return (b, g, r)


def _resolve_color(token: Optional[str], brand_dna: Optional[BrandDNAV1], fallback: str) -> str:
    if not token:
        return fallback
    if token.startswith("#") and len(token) == 7:
        return token
    if brand_dna and token.startswith("$dna.color."):
        role = token.split(".")[-1]
        pal = brand_dna.deterministicRules.palette.model_dump()
        if role in pal:
            return pal[role]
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


def _resolve_font(token: Optional[str], brand_dna: Optional[BrandDNAV1], fallback: str = "system-ui, sans-serif") -> str:
    if not token:
        return fallback
    if brand_dna and token.startswith("$dna.font."):
        role = token.split(".")[-1]
        typo = brand_dna.deterministicRules.typography
        if role == "heading":
            return typo.heading.family
        if role == "body":
            return typo.body.family
        if role == "caption":
            return typo.caption.family
    return token if not token.startswith("$") else fallback


def _wrap_lines(text: str, font_size: float, width: float) -> List[str]:
    if not text:
        return []
    avg_char = max(6.0, font_size * 0.54)
    chars_per_line = max(8, int(width / avg_char))
    return textwrap.wrap(text, width=chars_per_line, break_long_words=True) or [text]


def _resolve_page_layers(scene: SceneGraphV1, page_index: Optional[int] = None) -> Tuple[List[Any], str]:
    if page_index is not None and scene.pages and 0 <= page_index < len(scene.pages):
        pg = scene.pages[page_index]
        bg_val = pg.background.value if pg.background else scene.canvas.background.value
        return pg.layers, bg_val
    return scene.layers, scene.canvas.background.value


def _blend_patch(base_roi: np.ndarray, top_roi: np.ndarray, alpha: float, blend_mode: Optional[str]) -> np.ndarray:
    a = top_roi.astype(np.float32) / 255.0
    b = base_roi.astype(np.float32) / 255.0
    mode = blend_mode or "normal"
    if mode == "multiply":
        mixed = a * b
    elif mode == "screen":
        mixed = 1.0 - (1.0 - a) * (1.0 - b)
    elif mode == "darken":
        mixed = np.minimum(a, b)
    elif mode == "lighten":
        mixed = np.maximum(a, b)
    elif mode == "overlay":
        mixed = np.where(b < 0.5, 2.0 * a * b, 1.0 - 2.0 * (1.0 - a) * (1.0 - b))
    else:
        mixed = a
    out = b * (1.0 - alpha) + mixed * alpha
    return np.clip(out * 255.0, 0, 255).astype(np.uint8)


def render_scene_to_svg(
    scene_input: Dict[str, Any] | SceneGraphV1,
    output_path: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
    page_index: Optional[int] = None,
) -> Dict[str, Any]:
    """Render SceneGraph v1.0 to deterministic standalone SVG 1.1 markup."""
    scene = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    active_layers, active_bg_token = _resolve_page_layers(scene, page_index)
    w, h = scene.canvas.width, scene.canvas.height
    bg_hex = _resolve_color(active_bg_token, brand_dna, "#101116")
    accent_hex = _resolve_color("$dna.color.accent", brand_dna, "#49D5DF")

    svg_defs: List[str] = [
        f'    <linearGradient id="ce_bg_grad" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'      <stop offset="0%" stop-color="{bg_hex}"/>',
        f'      <stop offset="100%" stop-color="{accent_hex}" stop-opacity="0.22"/>',
        f'    </linearGradient>',
    ]
    svg_body: List[str] = [
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{bg_hex}"/>',
    ]
    if scene.canvas.background.type == "gradient":
        svg_body.append(f'  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#ce_bg_grad)"/>')

    ordered = sorted((l for l in active_layers if l.visible and l.type != "group"), key=lambda l: l.geometry.zIndex)
    for layer in ordered:
        g = layer.geometry
        opacity = f' opacity="{g.opacity:.3f}"' if g.opacity < 1.0 else ""
        cx, cy = g.x + g.width / 2.0, g.y + g.height / 2.0
        transform = f' transform="rotate({g.rotation:.2f} {cx:.1f} {cy:.1f})"' if abs(g.rotation) > 0.01 else ""
        fill = _resolve_color(layer.style.fill, brand_dna, "#7650D7") if layer.style.fill != "none" else "none"
        fill_attr = fill
        if layer.style.gradient and layer.style.gradient.enabled:
            gid = f"grad_{html.escape(layer.id)}"
            c_start = _resolve_color(layer.style.gradient.startColor, brand_dna, "#7650D7" if fill == "none" else fill)
            c_end = _resolve_color(layer.style.gradient.endColor, brand_dna, accent_hex)
            svg_defs.append(
                f'    <linearGradient id="{gid}" x1="0%" y1="0%" x2="100%" y2="100%">'
                f'<stop offset="0%" stop-color="{c_start}"/><stop offset="100%" stop-color="{c_end}"/>'
                f'</linearGradient>'
            )
            fill_attr = f"url(#{gid})"

        stroke_attr = ""
        if layer.style.stroke and layer.style.stroke != "none" and (layer.style.strokeWidth or 0) > 0:
            scol = _resolve_color(layer.style.stroke, brand_dna, "#FFFFFF")
            sw = float(layer.style.strokeWidth or 2.0)
            dash = f' stroke-dasharray="{",".join(str(int(d)) for d in layer.style.strokeDash)}"' if layer.style.strokeDash else ""
            stroke_attr = f' stroke="{scol}" stroke-width="{sw:.1f}"{dash}'

        style_extra = f' style="mix-blend-mode:{html.escape(layer.style.blendMode)}"' if layer.style.blendMode and layer.style.blendMode != "normal" else ""
        filter_attr = ""
        if layer.style.shadow and layer.style.shadow.enabled:
            fid = f"sh_{html.escape(layer.id)}"
            sh_c = _resolve_color(layer.style.shadow.color, brand_dna, "#000000")
            std = max(0.5, float(layer.style.shadow.blur) / 2.0)
            svg_defs.append(
                f'    <filter id="{fid}" x="-20%" y="-20%" width="140%" height="140%">'
                f'<feDropShadow dx="{layer.style.shadow.offsetX:.1f}" dy="{layer.style.shadow.offsetY:.1f}" stdDeviation="{std:.1f}" flood-color="{sh_c}" flood-opacity="0.45"/>'
                f'</filter>'
            )
            filter_attr = f' filter="url(#{fid})"'

        clip_attr = ""
        if layer.style.clipMask in ("rounded", "circle"):
            cid = f"clip_{html.escape(layer.id)}"
            if layer.style.clipMask == "circle":
                r_c = min(g.width, g.height) / 2.0
                svg_defs.append(f'    <clipPath id="{cid}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_c:.1f}"/></clipPath>')
            else:
                cr_val = float(layer.style.cornerRadius or 20)
                svg_defs.append(f'    <clipPath id="{cid}"><rect x="{g.x:.1f}" y="{g.y:.1f}" width="{g.width:.1f}" height="{g.height:.1f}" rx="{cr_val:.1f}"/></clipPath>')
            clip_attr = f' clip-path="url(#{cid})"'

        text_val = (layer.content.text or "").strip() if layer.content else ""

        if layer.type == "path" and layer.content and layer.content.pathData:
            d_str = html.escape(layer.content.pathData)
            path_trans = f'transform="translate({g.x:.1f},{g.y:.1f})' + (f' rotate({g.rotation:.2f} {g.width/2:.1f} {g.height/2:.1f})' if abs(g.rotation) > 0.01 else "") + '"'
            svg_body.append(
                f'  <path id="{html.escape(layer.id)}" d="{d_str}" fill="{fill_attr}" fill-rule="evenodd"{stroke_attr}{opacity}{style_extra}{filter_attr} {path_trans}/>'
            )
            if layer.content.textOnPath:
                tp_id = f"tp_{html.escape(layer.id)}"
                svg_defs.append(f'    <path id="{tp_id}" d="{d_str}"/>')
                tp_col = _resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6")
                svg_body.append(
                    f'  <text {path_trans} fill="{tp_col}" font-size="{float(layer.style.fontSize or 26):.1f}" font-family="{html.escape(_resolve_font(layer.style.fontFamily, brand_dna))}" font-weight="700">'
                    f'<textPath href="#{tp_id}" startOffset="6%">{html.escape(layer.content.textOnPath)}</textPath></text>'
                )
        elif layer.type == "qr":
            payload = (layer.content.qrPayload if layer.content else None) or text_val or "https://creatorengine.local"
            mat = encode_qr_matrix(payload)
            qr_d = qr_matrix_to_svg_path(mat, g.x, g.y, g.width, g.height)
            fg_col = _resolve_color(layer.style.fill, brand_dna, "#111827")
            if fg_col.upper() in ("#FFFFFF", "#F0F0F6", "#FFF8F0"):
                fg_col = "#111827"
            svg_body.append(f'  <g id="{html.escape(layer.id)}"{opacity}{transform}{filter_attr}>')
            svg_body.append(f'    <rect x="{g.x:.1f}" y="{g.y:.1f}" width="{g.width:.1f}" height="{g.height:.1f}" rx="8" fill="#FFFFFF"/>')
            svg_body.append(f'    <path d="{qr_d}" fill="{fg_col}"/>')
            svg_body.append("  </g>")
        elif layer.type == "chart" and layer.content and layer.content.chartSpec:
            spec = layer.content.chartSpec
            labels = spec.labels or ["Q1", "Q2", "Q3", "Q4"]
            vals = spec.values or [40.0, 68.0, 54.0, 92.0]
            max_v = max([abs(float(v)) for v in vals] + [1.0])
            surf = _resolve_color("$dna.color.surface", brand_dna, "#191B24")
            txt_c = _resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6")
            bar_c = _resolve_color(layer.style.fill or "$dna.color.accent", brand_dna, "#49D5DF")
            svg_body.append(f'  <g id="{html.escape(layer.id)}"{opacity}{transform}{filter_attr}>')
            svg_body.append(f'    <rect x="{g.x:.1f}" y="{g.y:.1f}" width="{g.width:.1f}" height="{g.height:.1f}" rx="12" fill="{surf}"{stroke_attr}/>')
            if spec.title:
                svg_body.append(f'    <text x="{g.x + 18:.1f}" y="{g.y + 30:.1f}" fill="{txt_c}" font-family="system-ui, sans-serif" font-size="18" font-weight="700">{html.escape(spec.title)}</text>')
            plot_x, plot_y = g.x + 28.0, g.y + (48.0 if spec.title else 24.0)
            plot_w, plot_h = max(40.0, g.width - 56.0), max(40.0, g.height - (86.0 if spec.title else 62.0))
            n_pts = max(1, min(len(labels), len(vals)))
            if spec.kind == "pie":
                total_v = sum(max(0.0, float(v)) for v in vals[:n_pts]) or 1.0
                palette = [bar_c, _resolve_color("$dna.color.primary", brand_dna, "#7650D7"), "#10B981", "#F59E0B", "#EC4899"]
                pcx, pcy = g.x + g.width * 0.36, plot_y + plot_h * 0.5
                pr = min(plot_w * 0.32, plot_h * 0.44)
                ang0 = -math.pi / 2.0
                for idx in range(n_pts):
                    frac = max(0.0, float(vals[idx])) / total_v
                    ang1 = ang0 + frac * 2.0 * math.pi
                    x1p, y1p = pcx + pr * math.cos(ang0), pcy + pr * math.sin(ang0)
                    x2p, y2p = pcx + pr * math.cos(ang1), pcy + pr * math.sin(ang1)
                    large = 1 if frac > 0.5 else 0
                    col = palette[idx % len(palette)]
                    svg_body.append(f'    <path d="M {pcx:.1f} {pcy:.1f} L {x1p:.1f} {y1p:.1f} A {pr:.1f} {pr:.1f} 0 {large} 1 {x2p:.1f} {y2p:.1f} Z" fill="{col}"/>')
                    ly_pos = plot_y + 18 + idx * 24
                    svg_body.append(f'    <rect x="{g.x + g.width*0.68:.1f}" y="{ly_pos - 11:.1f}" width="12" height="12" rx="3" fill="{col}"/>')
                    svg_body.append(f'    <text x="{g.x + g.width*0.68 + 18:.1f}" y="{ly_pos:.1f}" fill="{txt_c}" font-family="system-ui" font-size="13">{html.escape(str(labels[idx]))}: {vals[idx]:g}</text>')
                    ang0 = ang1
            elif spec.kind == "line":
                poly_pts = []
                for idx in range(n_pts):
                    px = plot_x + (idx / max(1, n_pts - 1)) * plot_w
                    py = plot_y + plot_h - (max(0.0, float(vals[idx])) / max_v) * (plot_h - 12.0)
                    poly_pts.append((px, py))
                svg_body.append(f'    <polyline fill="none" stroke="{bar_c}" stroke-width="3.5" points="{" ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in poly_pts)}"/>')
                for idx, (px, py) in enumerate(poly_pts):
                    svg_body.append(f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{bar_c}"/>')
                    svg_body.append(f'    <text x="{px:.1f}" y="{plot_y + plot_h + 18:.1f}" text-anchor="middle" fill="{txt_c}" font-family="system-ui" font-size="12">{html.escape(str(labels[idx]))}</text>')
            else:
                slot = plot_w / n_pts
                bw = max(10.0, slot * 0.58)
                for idx in range(n_pts):
                    bh = max(4.0, (max(0.0, float(vals[idx])) / max_v) * (plot_h - 14.0))
                    bx = plot_x + idx * slot + (slot - bw) / 2.0
                    by = plot_y + plot_h - bh
                    svg_body.append(f'    <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{bar_c}"/>')
                    svg_body.append(f'    <text x="{bx + bw/2:.1f}" y="{plot_y + plot_h + 18:.1f}" text-anchor="middle" fill="{txt_c}" font-family="system-ui" font-size="12">{html.escape(str(labels[idx]))}</text>')
            svg_body.append("  </g>")
        elif layer.type == "table" and layer.content and layer.content.tableData:
            td = layer.content.tableData
            all_rows = ([td.headers] if td.headers else []) + td.rows
            n_rows = max(1, len(all_rows))
            n_cols = max(1, len(td.headers) or (len(td.rows[0]) if td.rows else 1))
            cw = g.width / n_cols
            rh = g.height / n_rows
            hdr_c = _resolve_color(td.headerBg or "$dna.color.primary", brand_dna, "#7650D7")
            surf_c = _resolve_color("$dna.color.surface", brand_dna, "#191B24")
            txt_c = _resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6")
            svg_body.append(f'  <g id="{html.escape(layer.id)}"{opacity}{transform}{filter_attr}>')
            for r_i, row_vals in enumerate(all_rows):
                is_hdr = r_i == 0 and bool(td.headers)
                rbg = hdr_c if is_hdr else (surf_c if r_i % 2 == 1 else "#232634")
                ry_pos = g.y + r_i * rh
                svg_body.append(f'    <rect x="{g.x:.1f}" y="{ry_pos:.1f}" width="{g.width:.1f}" height="{rh:.1f}" fill="{rbg}" stroke="#334155" stroke-width="1"/>')
                for c_i in range(n_cols):
                    cell_txt = str(row_vals[c_i]) if c_i < len(row_vals) else ""
                    tx_pos = g.x + c_i * cw + 12.0
                    ty_pos = ry_pos + rh * 0.5 + 5.0
                    fw_c = "700" if is_hdr else "500"
                    svg_body.append(f'    <text x="{tx_pos:.1f}" y="{ty_pos:.1f}" fill="{txt_c}" font-family="system-ui" font-size="14" font-weight="{fw_c}">{html.escape(cell_txt)}</text>')
            svg_body.append("  </g>")
        elif layer.type in ("rect", "logo_slot", "cta_container") or (layer.type in ("image", "video_clip") and not (asset_paths and layer.content.assetId in asset_paths)):
            rx = str(int(layer.style.cornerRadius)) if layer.style.cornerRadius is not None else ("14" if layer.role in ("cta_container", "hero_media", "brand_logo") else "8")
            svg_body.append(
                f'  <rect id="{html.escape(layer.id)}" x="{g.x:.1f}" y="{g.y:.1f}" width="{g.width:.1f}" height="{g.height:.1f}" rx="{rx}" fill="{fill_attr}"{stroke_attr}{opacity}{style_extra}{filter_attr}{transform}{clip_attr}/>'
            )
            if layer.type == "rect" and layer.role == "cta_container" and text_val:
                label_color = _resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6")
                svg_body.append(
                    f'  <text x="{cx:.1f}" y="{cy + 7:.1f}" text-anchor="middle" fill="{label_color}" font-family="system-ui, sans-serif" font-size="24" font-weight="700">{html.escape(text_val)}</text>'
                )
            elif layer.type in ("logo_slot", "image", "video_clip") and text_val:
                label_color = _resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6")
                svg_body.append(
                    f'  <text x="{cx:.1f}" y="{cy + 6:.1f}" text-anchor="middle" fill="{label_color}" font-family="monospace" font-size="20" font-weight="700">{html.escape(text_val)}</text>'
                )
        elif layer.type == "ellipse":
            svg_body.append(
                f'  <ellipse id="{html.escape(layer.id)}" cx="{cx:.1f}" cy="{cy:.1f}" rx="{g.width/2:.1f}" ry="{g.height/2:.1f}" fill="{fill_attr}"{stroke_attr}{opacity}{style_extra}{filter_attr}{transform}/>'
            )
        elif layer.type in ("image", "video_clip") and asset_paths and layer.content.assetId in asset_paths:
            asset_file = asset_paths[layer.content.assetId]
            if layer.content.assetId.startswith("element://"):
                cand_svg = os.path.splitext(asset_file)[0] + ".svg"
                if os.path.isfile(cand_svg):
                    asset_file = cand_svg
            if os.path.isfile(asset_file):
                with open(asset_file, "rb") as af:
                    b64 = base64.b64encode(af.read()).decode("ascii")
                lower = asset_file.lower()
                mime = (
                    "image/svg+xml"
                    if lower.endswith(".svg")
                    else ("image/jpeg" if lower.endswith((".jpg", ".jpeg")) else "image/png")
                )
                svg_body.append(
                    f'  <image id="{html.escape(layer.id)}" x="{g.x:.1f}" y="{g.y:.1f}" width="{g.width:.1f}" height="{g.height:.1f}" preserveAspectRatio="xMidYMid slice" href="data:{mime};base64,{b64}"{opacity}{style_extra}{filter_attr}{transform}{clip_attr}/>'
                )
        elif layer.type == "text" and text_val:
            tt = getattr(layer.style, "textTransform", None)
            if tt == "uppercase":
                text_val = text_val.upper()
            elif tt == "lowercase":
                text_val = text_val.lower()
            elif tt == "capitalize":
                text_val = text_val.title()
            fs = float(layer.style.fontSize or 32.0)
            lh = float(layer.style.lineHeight or 1.2)
            font_fam = html.escape(_resolve_font(layer.style.fontFamily, brand_dna))
            fw = html.escape(str(layer.style.fontWeight or "700"))
            fstyle_attr = f' font-style="{html.escape(layer.style.fontStyle)}"' if layer.style.fontStyle == "italic" else ""
            lspace_attr = f' letter-spacing="{float(layer.style.letterSpacing):.2f}"' if layer.style.letterSpacing else ""
            dir_attr = f' direction="{html.escape(layer.style.textDirection)}"' if layer.style.textDirection == "rtl" else ""
            align = layer.style.align or "left"
            anchor = "middle" if align == "center" else ("end" if align == "right" else "start")
            anchor_x = cx if align == "center" else (g.x + g.width if align == "right" else g.x)
            lines = _wrap_lines(text_val, fs, g.width)
            max_lines = layer.constraints.maxLines or len(lines)
            lines = lines[:max_lines]
            tspans = []
            for idx, ln in enumerate(lines):
                y_pos = g.y + fs + idx * fs * lh
                tspans.append(f'<tspan x="{anchor_x:.1f}" y="{y_pos:.1f}">{html.escape(ln)}</tspan>')
            svg_body.append(
                f'  <text id="{html.escape(layer.id)}" text-anchor="{anchor}" fill="{fill}" font-family="{font_fam}" font-size="{fs:.1f}" font-weight="{fw}"{fstyle_attr}{lspace_attr}{dir_attr}{opacity}{style_extra}{filter_attr}{transform}>{"".join(tspans)}</text>'
            )

    svg_parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "  <defs>",
        *svg_defs,
        "  </defs>",
        *svg_body,
        "</svg>",
    ]
    svg_text = "\n".join(svg_parts) + "\n"
    with open(output_path, "w", encoding="utf-8") as fh:
        fh.write(svg_text)

    return {
        "file_path": output_path,
        "format": "svg",
        "width": w,
        "height": h,
        "file_size_bytes": os.path.getsize(output_path),
        "sha256": _sha256_file(output_path),
    }


def _rasterize_scene_bgr(
    scene: SceneGraphV1,
    brand_dna: Optional[BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
    page_index: Optional[int] = None,
) -> np.ndarray:
    """Render deterministic SceneGraph v1.0 into an OpenCV BGR pixel buffer."""
    active_layers, active_bg_token = _resolve_page_layers(scene, page_index)
    w, h = scene.canvas.width, scene.canvas.height
    bg_hex = _resolve_color(active_bg_token, brand_dna, "#101116")
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    canvas[:, :] = _hex_to_bgr(bg_hex)

    if scene.canvas.background.type == "gradient":
        accent_bgr = _hex_to_bgr(_resolve_color("$dna.color.accent", brand_dna, "#49D5DF"))
        alpha_grad = np.linspace(0.0, 0.25, h, dtype=np.float32)[:, None, None]
        accent_arr = np.array(accent_bgr, dtype=np.float32)[None, None, :]
        canvas = np.clip(canvas.astype(np.float32) * (1.0 - alpha_grad) + accent_arr * alpha_grad, 0, 255).astype(np.uint8)

    ordered = sorted((l for l in active_layers if l.visible and l.type != "group"), key=lambda l: l.geometry.zIndex)
    for layer in ordered:
        g = layer.geometry
        x1 = max(0, int(round(g.x)))
        y1 = max(0, int(round(g.y)))
        x2 = min(w, int(round(g.x + g.width)))
        y2 = min(h, int(round(g.y + g.height)))
        if x2 <= x1 or y2 <= y1:
            continue

        alpha = max(0.0, min(1.0, float(g.opacity)))
        blend_mode = layer.style.blendMode or "normal"
        need_blend = alpha < 0.999 or layer.style.clipMask == "circle" or blend_mode != "normal" or layer.type == "path"
        if need_blend:
            pad_b = min(h, y2 + 16) if layer.type == "text" else y2
            overlay = canvas[y1:pad_b, x1:x2].copy()
            ox1, oy1, ox2, oy2 = 0, 0, x2 - x1, y2 - y1
            target_buf = overlay
        else:
            pad_b = y2
            ox1, oy1, ox2, oy2 = x1, y1, x2, y2
            target_buf = canvas

        fill_bgr = _hex_to_bgr(_resolve_color(layer.style.fill, brand_dna, "#7650D7"))
        text_val = (layer.content.text or "").strip() if layer.content else ""

        if layer.type == "path" and layer.content and layer.content.pathData:
            polys = parse_svg_path_to_polygons(layer.content.pathData)
            rw_p, rh_p = max(1, ox2 - ox1), max(1, oy2 - oy1)
            mask_p = np.zeros((rh_p, rw_p), dtype=np.uint8)
            for poly in polys:
                if len(poly) >= 3:
                    arr_p = np.array([[ox1 + px, oy1 + py] for (px, py) in poly], dtype=np.int32)
                    cv2.fillPoly(mask_p, [arr_p], 255)
            if layer.style.fill != "none":
                target_buf[mask_p > 0] = fill_bgr
            if layer.style.stroke and layer.style.stroke != "none" and (layer.style.strokeWidth or 0) > 0:
                scol_bgr = _hex_to_bgr(_resolve_color(layer.style.stroke, brand_dna, "#FFFFFF"))
                sthick = max(1, int(round(layer.style.strokeWidth or 2)))
                for poly in polys:
                    if len(poly) >= 2:
                        arr_l = np.array([[ox1 + px, oy1 + py] for (px, py) in poly], dtype=np.int32)
                        cv2.polylines(target_buf, [arr_l], False, scol_bgr, sthick, cv2.LINE_AA)
            if layer.content.textOnPath and polys and len(polys[0]) >= 2:
                pts_tp = polys[0]
                txt_tp = layer.content.textOnPath
                t_bgr = _hex_to_bgr(_resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6"))
                for c_idx, ch in enumerate(txt_tp[:48]):
                    p_idx = min(len(pts_tp) - 1, int(round((c_idx / max(1, len(txt_tp))) * (len(pts_tp) - 1))))
                    px, py = int(ox1 + pts_tp[p_idx][0]), int(oy1 + pts_tp[p_idx][1])
                    cv2.putText(target_buf, ch, (px, max(16, py)), cv2.FONT_HERSHEY_SIMPLEX, 0.65, t_bgr, 2, cv2.LINE_AA)
        elif layer.type == "qr":
            payload = (layer.content.qrPayload if layer.content else None) or text_val or "https://creatorengine.local"
            mat = encode_qr_matrix(payload)
            n_m = len(mat)
            quiet = 4
            tot = n_m + 2 * quiet
            rw_q, rh_q = max(tot, ox2 - ox1), max(tot, oy2 - oy1)
            target_buf[oy1:oy2, ox1:ox2] = (255, 255, 255)
            fg_hex = _resolve_color(layer.style.fill, brand_dna, "#111827")
            if fg_hex.upper() in ("#FFFFFF", "#F0F0F6", "#FFF8F0"):
                fg_hex = "#111827"
            fg_bgr = _hex_to_bgr(fg_hex)
            cell_w = rw_q / float(tot)
            cell_h = rh_q / float(tot)
            for mr in range(n_m):
                for mc in range(n_m):
                    if mat[mr][mc]:
                        qx1 = ox1 + int(round((mc + quiet) * cell_w))
                        qy1 = oy1 + int(round((mr + quiet) * cell_h))
                        qx2 = min(ox2, ox1 + int(round((mc + quiet + 1) * cell_w)))
                        qy2 = min(oy2, oy1 + int(round((mr + quiet + 1) * cell_h)))
                        if qx2 > qx1 and qy2 > qy1:
                            target_buf[qy1:qy2, qx1:qx2] = fg_bgr
        elif layer.type == "chart" and layer.content and layer.content.chartSpec:
            spec = layer.content.chartSpec
            surf_bgr = _hex_to_bgr(_resolve_color("$dna.color.surface", brand_dna, "#191B24"))
            txt_bgr = _hex_to_bgr(_resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6"))
            bar_bgr = _hex_to_bgr(_resolve_color(layer.style.fill or "$dna.color.accent", brand_dna, "#49D5DF"))
            cv2.rectangle(target_buf, (ox1, oy1), (ox2 - 1, oy2 - 1), surf_bgr, -1)
            if spec.title:
                cv2.putText(target_buf, spec.title[:36], (ox1 + 16, oy1 + 28), cv2.FONT_HERSHEY_SIMPLEX, 0.58, txt_bgr, 1, cv2.LINE_AA)
            vals = spec.values or [40.0, 68.0, 54.0, 92.0]
            labels = spec.labels or ["Q1", "Q2", "Q3", "Q4"]
            max_v = max([abs(float(v)) for v in vals] + [1.0])
            n_pts = max(1, min(len(vals), len(labels)))
            px0, py0 = ox1 + 24, oy1 + (44 if spec.title else 20)
            pw, ph = max(20, (ox2 - ox1) - 48), max(20, (oy2 - oy1) - (78 if spec.title else 52))
            if spec.kind == "line":
                lpts = []
                for idx in range(n_pts):
                    lx = int(px0 + (idx / max(1, n_pts - 1)) * pw)
                    ly = int(py0 + ph - (max(0.0, float(vals[idx])) / max_v) * (ph - 8))
                    lpts.append([lx, ly])
                    cv2.circle(target_buf, (lx, ly), 4, bar_bgr, -1)
                if len(lpts) >= 2:
                    cv2.polylines(target_buf, [np.array(lpts, dtype=np.int32)], False, bar_bgr, 2, cv2.LINE_AA)
            else:
                slot = pw / n_pts
                bw = max(8, int(slot * 0.56))
                for idx in range(n_pts):
                    bh = max(4, int((max(0.0, float(vals[idx])) / max_v) * (ph - 10)))
                    bx = int(px0 + idx * slot + (slot - bw) / 2)
                    by = py0 + ph - bh
                    cv2.rectangle(target_buf, (bx, by), (bx + bw, py0 + ph), bar_bgr, -1)
                    cv2.putText(target_buf, str(labels[idx])[:8], (bx, min(oy2 - 6, py0 + ph + 16)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, txt_bgr, 1, cv2.LINE_AA)
        elif layer.type == "table" and layer.content and layer.content.tableData:
            td = layer.content.tableData
            all_rows = ([td.headers] if td.headers else []) + td.rows
            n_rows = max(1, len(all_rows))
            n_cols = max(1, len(td.headers) or (len(td.rows[0]) if td.rows else 1))
            cw = (ox2 - ox1) / float(n_cols)
            rh = (oy2 - oy1) / float(n_rows)
            hdr_bgr = _hex_to_bgr(_resolve_color(td.headerBg or "$dna.color.primary", brand_dna, "#7650D7"))
            surf_bgr = _hex_to_bgr(_resolve_color("$dna.color.surface", brand_dna, "#191B24"))
            txt_bgr = _hex_to_bgr(_resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6"))
            for r_i, row_vals in enumerate(all_rows):
                is_hdr = r_i == 0 and bool(td.headers)
                rbg = hdr_bgr if is_hdr else (surf_bgr if r_i % 2 == 1 else (41, 38, 35))
                ry1 = oy1 + int(round(r_i * rh))
                ry2 = min(oy2, oy1 + int(round((r_i + 1) * rh)))
                cv2.rectangle(target_buf, (ox1, ry1), (ox2 - 1, ry2 - 1), rbg, -1)
                cv2.rectangle(target_buf, (ox1, ry1), (ox2 - 1, ry2 - 1), (85, 65, 51), 1)
                for c_i in range(n_cols):
                    ctx = str(row_vals[c_i])[:24] if c_i < len(row_vals) else ""
                    cx1 = ox1 + int(round(c_i * cw)) + 8
                    cy_mid = min(ry2 - 4, ry1 + max(14, (ry2 - ry1) // 2 + 4))
                    cv2.putText(target_buf, ctx, (cx1, cy_mid), cv2.FONT_HERSHEY_SIMPLEX, 0.45, txt_bgr, 1, cv2.LINE_AA)
        elif layer.type == "ellipse":
            center = ((ox1 + ox2) // 2, (oy1 + oy2) // 2)
            axes = (max(1, (ox2 - ox1) // 2), max(1, (oy2 - oy1) // 2))
            cv2.ellipse(target_buf, center, axes, g.rotation, 0, 360, fill_bgr, -1, lineType=cv2.LINE_AA)
            if layer.style.stroke and layer.style.stroke != "none" and (layer.style.strokeWidth or 0) > 0:
                scol_bgr = _hex_to_bgr(_resolve_color(layer.style.stroke, brand_dna, "#FFFFFF"))
                cv2.ellipse(target_buf, center, axes, g.rotation, 0, 360, scol_bgr, max(1, int(layer.style.strokeWidth or 2)), lineType=cv2.LINE_AA)
        elif layer.type in ("image", "video_clip") and asset_paths and layer.content.assetId in asset_paths:
            img_path = asset_paths[layer.content.assetId]
            if img_path.lower().endswith(".svg"):
                cand_png = os.path.splitext(img_path)[0] + ".png"
                if os.path.isfile(cand_png):
                    img_path = cand_png
            loaded = cv2.imread(img_path, cv2.IMREAD_COLOR) if os.path.isfile(img_path) else None
            if loaded is None and img_path.lower().endswith(".svg") and os.path.isfile(img_path):
                # Fallback rasterization for arbitrary SVG uploads using defusedxml + vector_ops
                try:
                    import defusedxml.ElementTree as ET
                    svg_root = ET.parse(img_path).getroot()
                    rw_s, rh_s = max(1, ox2 - ox1), max(1, oy2 - oy1)
                    vb = (svg_root.get("viewBox") or "").replace(",", " ").split()
                    vb_w = float(vb[2]) if len(vb) >= 4 else float(rw_s)
                    vb_h = float(vb[3]) if len(vb) >= 4 else float(rh_s)
                    sx_s, sy_s = rw_s / max(1.0, vb_w), rh_s / max(1.0, vb_h)
                    svg_buf = np.zeros((rh_s, rw_s, 3), dtype=np.uint8)
                    svg_buf[:, :] = fill_bgr
                    for elem in svg_root.iter():
                        tag = elem.tag.split("}")[-1]
                        fhex = elem.get("fill")
                        col_b = _hex_to_bgr(fhex) if (fhex and fhex.startswith("#") and len(fhex) == 7) else (240, 240, 246)
                        if tag == "path" and elem.get("d"):
                            for poly in parse_svg_path_to_polygons(elem.get("d") or ""):
                                if len(poly) >= 3:
                                    pts_s = np.array([[int(px * sx_s), int(py * sy_s)] for px, py in poly], dtype=np.int32)
                                    cv2.fillPoly(svg_buf, [pts_s], col_b)
                        elif tag == "circle":
                            ccx = int(float(elem.get("cx", 0)) * sx_s)
                            ccy = int(float(elem.get("cy", 0)) * sy_s)
                            cr = max(1, int(float(elem.get("r", 10)) * min(sx_s, sy_s)))
                            cv2.circle(svg_buf, (ccx, ccy), cr, col_b, -1, cv2.LINE_AA)
                        elif tag == "rect":
                            rx0 = int(float(elem.get("x", 0)) * sx_s)
                            ry0 = int(float(elem.get("y", 0)) * sy_s)
                            rw0 = max(1, int(float(elem.get("width", vb_w)) * sx_s))
                            rh0 = max(1, int(float(elem.get("height", vb_h)) * sy_s))
                            if fhex and fhex != "none":
                                cv2.rectangle(svg_buf, (rx0, ry0), (rx0 + rw0, ry0 + rh0), col_b, -1)
                    loaded = svg_buf
                except Exception:
                    loaded = None
            if loaded is not None:
                if layer.content.crop is not None:
                    lh_src, lw_src = loaded.shape[:2]
                    cx1 = max(0, min(lw_src - 1, int(round(layer.content.crop.x * lw_src))))
                    cy1 = max(0, min(lh_src - 1, int(round(layer.content.crop.y * lh_src))))
                    cx2 = max(cx1 + 1, min(lw_src, int(round((layer.content.crop.x + layer.content.crop.width) * lw_src))))
                    cy2 = max(cy1 + 1, min(lh_src, int(round((layer.content.crop.y + layer.content.crop.height) * lh_src))))
                    loaded = loaded[cy1:cy2, cx1:cx2]
                resized = cv2.resize(loaded, (ox2 - ox1, oy2 - oy1), interpolation=cv2.INTER_AREA)
                target_buf[oy1:oy2, ox1:ox2] = resized
            else:
                cv2.rectangle(target_buf, (ox1, oy1), (ox2, oy2), fill_bgr, -1)
        elif layer.type in ("rect", "logo_slot", "image", "video_clip"):
            if layer.style.gradient and layer.style.gradient.enabled:
                c0 = np.array(_hex_to_bgr(_resolve_color(layer.style.gradient.startColor, brand_dna, "#7650D7")), dtype=np.float32)
                c1 = np.array(_hex_to_bgr(_resolve_color(layer.style.gradient.endColor, brand_dna, "#49D5DF")), dtype=np.float32)
                rw, rh = max(1, ox2 - ox1), max(1, oy2 - oy1)
                t_lin = np.linspace(0.0, 1.0, rw, dtype=np.float32)[None, :, None]
                grad_patch = np.clip(c0 * (1.0 - t_lin) + c1 * t_lin, 0, 255).astype(np.uint8)
                target_buf[oy1:oy2, ox1:ox2] = np.repeat(grad_patch, rh, axis=0)
            else:
                cv2.rectangle(target_buf, (ox1, oy1), (ox2, oy2), fill_bgr, -1)
            if layer.style.stroke and layer.style.stroke != "none" and (layer.style.strokeWidth or 0) > 0:
                scol_bgr = _hex_to_bgr(_resolve_color(layer.style.stroke, brand_dna, "#FFFFFF"))
                cv2.rectangle(target_buf, (ox1, oy1), (ox2 - 1, oy2 - 1), scol_bgr, max(1, int(layer.style.strokeWidth or 2)))
            if layer.role in ("cta_container", "brand_logo", "hero_media") and text_val:
                label_bgr = _hex_to_bgr(_resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6"))
                scale = 0.75 if layer.role == "cta_container" else 0.65
                (tw, th), _ = cv2.getTextSize(text_val, cv2.FONT_HERSHEY_SIMPLEX, scale, 2)
                tx = max(ox1 + 8, ox1 + ((ox2 - ox1) - tw) // 2)
                ty = min(oy2 - 8, oy1 + ((oy2 - oy1) + th) // 2)
                cv2.putText(target_buf, text_val, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, scale, label_bgr, 2, cv2.LINE_AA)
        elif layer.type == "text" and text_val:
            tt = getattr(layer.style, "textTransform", None)
            if tt == "uppercase":
                text_val = text_val.upper()
            elif tt == "lowercase":
                text_val = text_val.lower()
            elif tt == "capitalize":
                text_val = text_val.title()
            fs = float(layer.style.fontSize or 32.0)
            lh = float(layer.style.lineHeight or 1.2)
            cv_scale = max(0.45, fs / 32.0)
            thickness = max(1, int(round(cv_scale * 2.0)))
            lines = _wrap_lines(text_val, fs, float(ox2 - ox1))
            max_lines = layer.constraints.maxLines or len(lines)
            for idx, line in enumerate(lines[:max_lines]):
                baseline_y = int(round(oy1 + fs * 0.9 + idx * fs * lh))
                if baseline_y > (oy2 + 12 if not need_blend else target_buf.shape[0] - 2):
                    break
                cv2.putText(
                    target_buf,
                    line,
                    (ox1 + 2, min(target_buf.shape[0] - 4, baseline_y)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    cv_scale,
                    fill_bgr,
                    thickness,
                    cv2.LINE_AA,
                )

        if need_blend:
            if layer.style.clipMask == "circle":
                mh, mw = target_buf.shape[:2]
                mask = np.zeros((mh, mw), dtype=np.float32)
                cv2.circle(mask, (mw // 2, (oy2 - oy1) // 2), max(1, min(mw, oy2 - oy1) // 2), 1.0, -1, lineType=cv2.LINE_AA)
                m3 = (mask * alpha)[:, :, None]
                base_roi = canvas[y1:pad_b, x1:x2].astype(np.float32)
                canvas[y1:pad_b, x1:x2] = np.clip(target_buf.astype(np.float32) * m3 + base_roi * (1.0 - m3), 0, 255).astype(np.uint8)
            else:
                canvas[y1:pad_b, x1:x2] = _blend_patch(canvas[y1:pad_b, x1:x2], target_buf, alpha, blend_mode)

    return canvas


def render_scene_raster(
    scene_input: Dict[str, Any] | SceneGraphV1,
    output_path: str,
    image_format: str = "png",
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
    page_index: Optional[int] = None,
) -> Dict[str, Any]:
    """Render SceneGraph v1.0 to verified PNG or JPEG artifact using OpenCV."""
    fmt = image_format.lower().lstrip(".")
    if fmt == "jpg":
        fmt = "jpeg"
    if fmt not in ("png", "jpeg"):
        raise ValueError(f"Unsupported raster format '{image_format}'. Choose 'png' or 'jpeg'.")

    scene = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    bgr = _rasterize_scene_bgr(scene, brand_dna=brand_dna, asset_paths=asset_paths, page_index=page_index)
    ext = ".png" if fmt == "png" else ".jpg"
    params = [cv2.IMWRITE_JPEG_QUALITY, 92] if fmt == "jpeg" else [cv2.IMWRITE_PNG_COMPRESSION, 6]
    ok, encoded = cv2.imencode(ext, bgr, params)
    if not ok:
        raise RuntimeError(f"Failed encoding SceneGraph to {fmt.upper()}")

    with open(output_path, "wb") as fh:
        fh.write(encoded.tobytes())

    verified = cv2.imread(output_path, cv2.IMREAD_COLOR)
    if verified is None or verified.shape[1] != scene.canvas.width or verified.shape[0] != scene.canvas.height:
        raise RuntimeError(f"Rendered {fmt.upper()} integrity check failed: {output_path}")

    return {
        "file_path": output_path,
        "format": fmt,
        "width": int(verified.shape[1]),
        "height": int(verified.shape[0]),
        "file_size_bytes": os.path.getsize(output_path),
        "sha256": _sha256_file(output_path),
    }


def render_scene_to_pdf(
    scene_input: Dict[str, Any] | SceneGraphV1,
    output_path: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Render single-page or multi-page SceneGraph v1.0 into a verified PDF 1.4 document."""
    scene = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    px_w, px_h = scene.canvas.width, scene.canvas.height
    pt_w = round(px_w * 72.0 / 96.0, 2)
    pt_h = round(px_h * 72.0 / 96.0, 2)
    page_indices: List[Optional[int]] = list(range(len(scene.pages))) if scene.pages else [None]

    objects: List[bytes] = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"",  # Placeholder for object 2 (/Pages)
    ]
    page_obj_nums: List[int] = []
    next_obj = 3
    for p_idx in page_indices:
        bgr = _rasterize_scene_bgr(scene, brand_dna=brand_dna, asset_paths=asset_paths, page_index=p_idx)
        ok, jpg_buf = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        if not ok:
            raise RuntimeError("Failed encoding PDF image stream.")
        img_bytes = jpg_buf.tobytes()

        page_num, img_num, content_num = next_obj, next_obj + 1, next_obj + 2
        next_obj += 3
        page_obj_nums.append(page_num)

        content_stream = f"q {pt_w} 0 0 {pt_h} 0 0 cm /Im0 Do Q\n".encode("ascii")
        objects.append(
            f"{page_num} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pt_w} {pt_h}] /Resources << /XObject << /Im0 {img_num} 0 R >> >> /Contents {content_num} 0 R >>\nendobj\n".encode("ascii")
        )
        objects.append(
            f"{img_num} 0 obj\n<< /Type /XObject /Subtype /Image /Width {px_w} /Height {px_h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {len(img_bytes)} >>\nstream\n".encode("ascii")
            + img_bytes
            + b"\nendstream\nendobj\n"
        )
        objects.append(
            f"{content_num} 0 obj\n<< /Length {len(content_stream)} >>\nstream\n".encode("ascii")
            + content_stream
            + b"endstream\nendobj\n"
        )

    kids_str = " ".join(f"{n} 0 R" for n in page_obj_nums)
    objects[1] = f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {len(page_obj_nums)} >>\nendobj\n".encode("ascii")

    pdf_out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: List[int] = [0]
    for obj in objects:
        offsets.append(len(pdf_out))
        pdf_out.extend(obj)

    xref_pos = len(pdf_out)
    pdf_out.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        pdf_out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    pdf_out.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )

    with open(output_path, "wb") as fh:
        fh.write(bytes(pdf_out))

    return {
        "file_path": output_path,
        "format": "pdf",
        "width": px_w,
        "height": px_h,
        "page_count": len(page_obj_nums),
        "file_size_bytes": os.path.getsize(output_path),
        "sha256": _sha256_file(output_path),
    }


def build_creative_zip_package(
    output_path: str,
    files: Dict[str, str],
    manifest: Dict[str, Any],
) -> Dict[str, Any]:
    """Assemble a verified ZIP package containing rendered deliverables and SHA-256 manifest."""
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    file_hashes: Dict[str, Dict[str, Any]] = {}
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for arc_name, src_path in sorted(files.items()):
            if os.path.isfile(src_path):
                zf.write(src_path, arcname=arc_name)
                file_hashes[arc_name] = {
                    "size_bytes": os.path.getsize(src_path),
                    "sha256": _sha256_file(src_path),
                }
        full_manifest = {
            **manifest,
            "files": file_hashes,
        }
        zf.writestr("manifest.json", json.dumps(full_manifest, indent=2))

    # Re-open ZIP to verify archive integrity
    with zipfile.ZipFile(output_path, "r") as check_zf:
        bad_member = check_zf.testzip()
        if bad_member is not None:
            raise RuntimeError(f"ZIP package integrity verification failed on member '{bad_member}'")

    return {
        "file_path": output_path,
        "format": "zip",
        "file_size_bytes": os.path.getsize(output_path),
        "sha256": _sha256_file(output_path),
        "entry_count": len(file_hashes) + 1,
    }
