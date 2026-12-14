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
import os
import textwrap
import zipfile
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.reflow.scene_graph import SceneGraphV1, validate_scene_graph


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


def render_scene_to_svg(
    scene_input: Dict[str, Any] | SceneGraphV1,
    output_path: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Render SceneGraph v1.0 to deterministic standalone SVG 1.1 markup."""
    scene = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    w, h = scene.canvas.width, scene.canvas.height
    bg_hex = _resolve_color(scene.canvas.background.value, brand_dna, "#101116")
    accent_hex = _resolve_color("$dna.color.accent", brand_dna, "#49D5DF")

    svg_parts: List[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        f'  <defs>',
        f'    <linearGradient id="ce_bg_grad" x1="0%" y1="0%" x2="100%" y2="100%">',
        f'      <stop offset="0%" stop-color="{bg_hex}"/>',
        f'      <stop offset="100%" stop-color="{accent_hex}" stop-opacity="0.22"/>',
        f'    </linearGradient>',
        f'  </defs>',
        f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{bg_hex}"/>',
    ]
    if scene.canvas.background.type == "gradient":
        svg_parts.append(f'  <rect x="0" y="0" width="{w}" height="{h}" fill="url(#ce_bg_grad)"/>')

    ordered = sorted((l for l in scene.layers if l.visible and l.type != "group"), key=lambda l: l.geometry.zIndex)
    for layer in ordered:
        g = layer.geometry
        opacity = f' opacity="{g.opacity:.3f}"' if g.opacity < 1.0 else ""
        cx, cy = g.x + g.width / 2.0, g.y + g.height / 2.0
        transform = f' transform="rotate({g.rotation:.2f} {cx:.1f} {cy:.1f})"' if abs(g.rotation) > 0.01 else ""
        fill = _resolve_color(layer.style.fill, brand_dna, "#7650D7")
        text_val = (layer.content.text or "").strip() if layer.content else ""

        if layer.type in ("rect", "logo_slot", "cta_container") or (layer.type in ("image", "video_clip") and not (asset_paths and layer.content.assetId in asset_paths)):
            rx = "14" if layer.role in ("cta_container", "hero_media", "brand_logo") else "8"
            svg_parts.append(
                f'  <rect id="{html.escape(layer.id)}" x="{g.x:.1f}" y="{g.y:.1f}" width="{g.width:.1f}" height="{g.height:.1f}" rx="{rx}" fill="{fill}"{opacity}{transform}/>'
            )
            if layer.type == "rect" and layer.role == "cta_container" and text_val:
                label_color = _resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6")
                svg_parts.append(
                    f'  <text x="{cx:.1f}" y="{cy + 7:.1f}" text-anchor="middle" fill="{label_color}" font-family="system-ui, sans-serif" font-size="24" font-weight="700">{html.escape(text_val)}</text>'
                )
            elif layer.type in ("logo_slot", "image", "video_clip") and text_val:
                label_color = _resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6")
                svg_parts.append(
                    f'  <text x="{cx:.1f}" y="{cy + 6:.1f}" text-anchor="middle" fill="{label_color}" font-family="monospace" font-size="20" font-weight="700">{html.escape(text_val)}</text>'
                )
        elif layer.type == "ellipse":
            svg_parts.append(
                f'  <ellipse id="{html.escape(layer.id)}" cx="{cx:.1f}" cy="{cy:.1f}" rx="{g.width/2:.1f}" ry="{g.height/2:.1f}" fill="{fill}"{opacity}{transform}/>'
            )
        elif layer.type in ("image", "video_clip") and asset_paths and layer.content.assetId in asset_paths:
            asset_file = asset_paths[layer.content.assetId]
            if os.path.isfile(asset_file):
                with open(asset_file, "rb") as af:
                    b64 = base64.b64encode(af.read()).decode("ascii")
                mime = "image/jpeg" if asset_file.lower().endswith((".jpg", ".jpeg")) else "image/png"
                svg_parts.append(
                    f'  <image id="{html.escape(layer.id)}" x="{g.x:.1f}" y="{g.y:.1f}" width="{g.width:.1f}" height="{g.height:.1f}" preserveAspectRatio="xMidYMid slice" href="data:{mime};base64,{b64}"{opacity}{transform}/>'
                )
        elif layer.type == "text" and text_val:
            fs = float(layer.style.fontSize or 32.0)
            lh = float(layer.style.lineHeight or 1.2)
            font_fam = html.escape(_resolve_font(layer.style.fontFamily, brand_dna))
            fw = html.escape(str(layer.style.fontWeight or "700"))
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
            svg_parts.append(
                f'  <text id="{html.escape(layer.id)}" text-anchor="{anchor}" fill="{fill}" font-family="{font_fam}" font-size="{fs:.1f}" font-weight="{fw}"{opacity}{transform}>{"".join(tspans)}</text>'
            )

    svg_parts.append("</svg>")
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
) -> np.ndarray:
    """Render deterministic SceneGraph v1.0 into an OpenCV BGR pixel buffer."""
    w, h = scene.canvas.width, scene.canvas.height
    bg_hex = _resolve_color(scene.canvas.background.value, brand_dna, "#101116")
    canvas = np.zeros((h, w, 3), dtype=np.uint8)
    canvas[:, :] = _hex_to_bgr(bg_hex)

    if scene.canvas.background.type == "gradient":
        accent_bgr = _hex_to_bgr(_resolve_color("$dna.color.accent", brand_dna, "#49D5DF"))
        alpha_grad = np.linspace(0.0, 0.25, h, dtype=np.float32)[:, None, None]
        accent_arr = np.array(accent_bgr, dtype=np.float32)[None, None, :]
        canvas = np.clip(canvas.astype(np.float32) * (1.0 - alpha_grad) + accent_arr * alpha_grad, 0, 255).astype(np.uint8)

    ordered = sorted((l for l in scene.layers if l.visible and l.type != "group"), key=lambda l: l.geometry.zIndex)
    for layer in ordered:
        g = layer.geometry
        x1 = max(0, int(round(g.x)))
        y1 = max(0, int(round(g.y)))
        x2 = min(w, int(round(g.x + g.width)))
        y2 = min(h, int(round(g.y + g.height)))
        if x2 <= x1 or y2 <= y1:
            continue

        overlay = canvas.copy()
        fill_bgr = _hex_to_bgr(_resolve_color(layer.style.fill, brand_dna, "#7650D7"))
        text_val = (layer.content.text or "").strip() if layer.content else ""

        if layer.type == "ellipse":
            center = ((x1 + x2) // 2, (y1 + y2) // 2)
            axes = (max(1, (x2 - x1) // 2), max(1, (y2 - y1) // 2))
            cv2.ellipse(overlay, center, axes, g.rotation, 0, 360, fill_bgr, -1, lineType=cv2.LINE_AA)
        elif layer.type in ("image", "video_clip") and asset_paths and layer.content.assetId in asset_paths:
            img_path = asset_paths[layer.content.assetId]
            loaded = cv2.imread(img_path, cv2.IMREAD_COLOR) if os.path.isfile(img_path) else None
            if loaded is not None:
                resized = cv2.resize(loaded, (x2 - x1, y2 - y1), interpolation=cv2.INTER_AREA)
                overlay[y1:y2, x1:x2] = resized
            else:
                cv2.rectangle(overlay, (x1, y1), (x2, y2), fill_bgr, -1)
        elif layer.type in ("rect", "logo_slot", "image", "video_clip"):
            cv2.rectangle(overlay, (x1, y1), (x2, y2), fill_bgr, -1)
            if layer.role in ("cta_container", "brand_logo", "hero_media") and text_val:
                label_bgr = _hex_to_bgr(_resolve_color("$dna.color.text_primary", brand_dna, "#F0F0F6"))
                scale = 0.75 if layer.role == "cta_container" else 0.65
                (tw, th), _ = cv2.getTextSize(text_val, cv2.FONT_HERSHEY_SIMPLEX, scale, 2)
                tx = max(x1 + 8, x1 + ((x2 - x1) - tw) // 2)
                ty = min(y2 - 8, y1 + ((y2 - y1) + th) // 2)
                cv2.putText(overlay, text_val, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, scale, label_bgr, 2, cv2.LINE_AA)
        elif layer.type == "text" and text_val:
            fs = float(layer.style.fontSize or 32.0)
            lh = float(layer.style.lineHeight or 1.2)
            cv_scale = max(0.45, fs / 32.0)
            thickness = max(1, int(round(cv_scale * 2.0)))
            lines = _wrap_lines(text_val, fs, float(x2 - x1))
            max_lines = layer.constraints.maxLines or len(lines)
            for idx, line in enumerate(lines[:max_lines]):
                baseline_y = int(round(y1 + fs * 0.9 + idx * fs * lh))
                if baseline_y > y2 + 12:
                    break
                cv2.putText(
                    overlay,
                    line,
                    (x1 + 2, min(h - 4, baseline_y)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    cv_scale,
                    fill_bgr,
                    thickness,
                    cv2.LINE_AA,
                )

        alpha = max(0.0, min(1.0, float(g.opacity)))
        if alpha < 0.999:
            canvas = cv2.addWeighted(overlay, alpha, canvas, 1.0 - alpha, 0.0)
        else:
            canvas = overlay

    return canvas


def render_scene_raster(
    scene_input: Dict[str, Any] | SceneGraphV1,
    output_path: str,
    image_format: str = "png",
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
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

    bgr = _rasterize_scene_bgr(scene, brand_dna=brand_dna, asset_paths=asset_paths)
    ext = ".png" if fmt == "png" else ".jpg"
    params = [cv2.IMWRITE_JPEG_QUALITY, 92] if fmt == "jpeg" else [cv2.IMWRITE_PNG_COMPRESSION, 6]
    ok, encoded = cv2.imencode(ext, bgr, params)
    if not ok:
        raise RuntimeError(f"Failed encoding SceneGraph to {fmt.upper()}")

    with open(output_path, "wb") as fh:
        fh.write(encoded.tobytes())

    # Binary integrity & dimension re-read verification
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
    """Render SceneGraph v1.0 into a deterministic self-contained PDF 1.4 document."""
    scene = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    bgr = _rasterize_scene_bgr(scene, brand_dna=brand_dna, asset_paths=asset_paths)
    ok, jpg_buf = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        raise RuntimeError("Failed encoding PDF image stream.")
    img_bytes = jpg_buf.tobytes()

    px_w, px_h = scene.canvas.width, scene.canvas.height
    pt_w = round(px_w * 72.0 / 96.0, 2)
    pt_h = round(px_h * 72.0 / 96.0, 2)

    content_stream = f"q {pt_w} 0 0 {pt_h} 0 0 cm /Im0 Do Q\n".encode("ascii")

    objects: List[bytes] = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pt_w} {pt_h}] /Resources << /XObject << /Im0 4 0 R >> >> /Contents 5 0 R >>\nendobj\n".encode("ascii"),
        (
            f"4 0 obj\n<< /Type /XObject /Subtype /Image /Width {px_w} /Height {px_h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length {len(img_bytes)} >>\nstream\n".encode("ascii")
            + img_bytes
            + b"\nendstream\nendobj\n"
        ),
        (
            f"5 0 obj\n<< /Length {len(content_stream)} >>\nstream\n".encode("ascii")
            + content_stream
            + b"endstream\nendobj\n"
        ),
    ]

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
