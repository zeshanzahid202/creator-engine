"""
Creator Engine — Complete Clean-Room Image Studio Engine (`engines.enhancement.image_studio`)
Powered by verified Apache-2.0 OpenCV + NumPy (no proprietary/heavy neural diffusion downloads).
Supports crop, resize, rotate, flip, brightness, contrast, saturation, presets, aspect-ratio convert,
Lanczos 2x upscale, border-aware foreground matte cut (offline heuristic), compression & PNG/JPEG/WEBP export.
"""

from __future__ import annotations

import hashlib
import os
from typing import Any, Dict, Optional, Tuple

import cv2
import numpy as np

IMAGE_ASPECT_RATIOS: Dict[str, Tuple[int, int]] = {
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
}


def inspect_image_metadata(file_path: str) -> Dict[str, Any]:
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Image file not found: {file_path}")
    img = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Could not decode raster image: {file_path}")
    h, w = img.shape[:2]
    channels = 1 if img.ndim == 2 else int(img.shape[2])
    bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR) if channels == 4 else (cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if channels == 1 else img)
    mean_bgr = [round(float(x), 1) for x in bgr.mean(axis=(0, 1))]
    luminance = round(float(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).mean()), 1)
    ext = os.path.splitext(file_path)[1].lower().lstrip(".") or "png"
    gcd_val = int(np.gcd(w, h)) or 1
    return {
        "file_path": file_path,
        "format": "jpeg" if ext == "jpg" else ext,
        "width": int(w),
        "height": int(h),
        "channels": channels,
        "has_alpha": channels == 4,
        "file_size_bytes": os.path.getsize(file_path),
        "aspect_label": f"{w // gcd_val}:{h // gcd_val}",
        "mean_luminance": luminance,
        "mean_rgb": [mean_bgr[2], mean_bgr[1], mean_bgr[0]],
    }


def _apply_tone_and_color(
    img: np.ndarray,
    brightness: float = 0.0,
    contrast: float = 1.0,
    saturation: float = 1.0,
    temperature: float = 0.0,
) -> np.ndarray:
    has_alpha = img.ndim == 3 and img.shape[2] == 4
    alpha = img[:, :, 3] if has_alpha else None
    bgr = img[:, :, :3].copy() if has_alpha else (cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if img.ndim == 2 else img.copy())

    if abs(brightness) > 0.01 or abs(contrast - 1.0) > 0.005:
        c = max(0.2, min(3.0, float(contrast)))
        b = max(-100.0, min(100.0, float(brightness)))
        bgr = cv2.convertScaleAbs(bgr, alpha=c, beta=b)

    if abs(temperature) > 0.01:
        temp = max(-100.0, min(100.0, float(temperature)))
        delta = temp * 0.45
        bgr_f = bgr.astype(np.float32)
        bgr_f[:, :, 2] = np.clip(bgr_f[:, :, 2] + delta, 0, 255)  # Red
        bgr_f[:, :, 0] = np.clip(bgr_f[:, :, 0] - delta, 0, 255)  # Blue
        bgr = bgr_f.astype(np.uint8)

    if abs(saturation - 1.0) > 0.005:
        s = max(0.0, min(3.0, float(saturation)))
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * s, 0, 255)
        bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    if has_alpha and alpha is not None:
        return np.dstack([bgr, alpha])
    return bgr


def _apply_filter_preset(img: np.ndarray, filter_preset: str, brand_hex: Optional[str] = None) -> np.ndarray:
    preset = (filter_preset or "none").strip().lower()
    if preset in ("none", ""):
        return img
    has_alpha = img.ndim == 3 and img.shape[2] == 4
    alpha = img[:, :, 3] if has_alpha else None
    bgr = img[:, :, :3].copy() if has_alpha else img.copy()

    if preset == "grayscale":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    elif preset == "sepia":
        kernel = np.array([[0.272, 0.534, 0.131], [0.349, 0.686, 0.168], [0.393, 0.769, 0.189]], dtype=np.float32)
        bgr = np.clip(cv2.transform(bgr.astype(np.float32), kernel), 0, 255).astype(np.uint8)
    elif preset == "sharpen":
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        bgr = np.clip(cv2.filter2D(bgr, -1, kernel), 0, 255).astype(np.uint8)
    elif preset == "blur":
        bgr = cv2.GaussianBlur(bgr, (9, 9), 0)
    elif preset == "vintage":
        b_ch, g_ch, r_ch = cv2.split(bgr.astype(np.float32))
        b_ch = np.clip(b_ch * 0.88, 0, 255)
        r_ch = np.clip(r_ch * 1.12 + 8, 0, 255)
        bgr = cv2.merge([b_ch.astype(np.uint8), g_ch.astype(np.uint8), r_ch.astype(np.uint8)])
    elif preset == "brand_tint":
        clean = (brand_hex or "#0057FF").lstrip("#")
        if len(clean) == 6:
            tint_bgr = np.array([int(clean[4:6], 16), int(clean[2:4], 16), int(clean[0:2], 16)], dtype=np.float32)
        else:
            tint_bgr = np.array([255.0, 87.0, 0.0], dtype=np.float32)
        bgr = np.clip(bgr.astype(np.float32) * 0.8 + tint_bgr * 0.2, 0, 255).astype(np.uint8)
    elif preset == "duotone_cobalt":
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        shadow_bgr = np.array([32.0, 18.0, 11.0], dtype=np.float32)
        high_bgr = np.array([255.0, 132.0, 0.0], dtype=np.float32)
        duotone = shadow_bgr[None, None, :] * (1.0 - gray[:, :, None]) + high_bgr[None, None, :] * gray[:, :, None]
        bgr = np.clip(duotone, 0, 255).astype(np.uint8)
    elif preset == "cinema_lut":
        f = bgr.astype(np.float32) / 255.0
        f[:, :, 0] = np.clip(f[:, :, 0] * 0.94 + 0.05 * (1.0 - f[:, :, 0]), 0.0, 1.0)
        f[:, :, 2] = np.clip(f[:, :, 2] * 1.07, 0.0, 1.0)
        h, w = bgr.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dist = ((xx - w / 2.0) / max(1.0, w / 2.0)) ** 2 + ((yy - h / 2.0) / max(1.0, h / 2.0)) ** 2
        vignette = np.clip(1.0 - 0.26 * dist, 0.55, 1.0)[:, :, None]
        bgr = np.clip(f * vignette * 255.0, 0, 255).astype(np.uint8)
    elif preset == "clarity_punch":
        blurred = cv2.GaussianBlur(bgr, (0, 0), 2.0)
        bgr = np.clip(cv2.addWeighted(bgr, 1.45, blurred, -0.45, 0), 0, 255).astype(np.uint8)
    elif preset == "film_grain":
        rng = np.random.default_rng(seed=42)
        noise = rng.normal(0.0, 10.5, size=bgr.shape[:2]).astype(np.float32)[:, :, None]
        bgr = np.clip(bgr.astype(np.float32) * 1.04 + noise, 0, 255).astype(np.uint8)

    if has_alpha and alpha is not None:
        return np.dstack([bgr, alpha])
    return bgr


def _convert_aspect(img: np.ndarray, aspect_ratio: str, mode: str = "crop") -> np.ndarray:
    if aspect_ratio not in IMAGE_ASPECT_RATIOS:
        return img
    tw, th = IMAGE_ASPECT_RATIOS[aspect_ratio]
    ih, iw = img.shape[:2]
    target_ar = tw / th
    cur_ar = iw / ih

    if mode == "pad":
        scale = min(tw / iw, th / ih)
        nw, nh = max(1, int(round(iw * scale))), max(1, int(round(ih * scale)))
        resized = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LANCZOS4)
        channels = 1 if resized.ndim == 2 else resized.shape[2]
        canvas = np.zeros((th, tw, channels), dtype=np.uint8)
        y0 = (th - nh) // 2
        x0 = (tw - nw) // 2
        canvas[y0:y0 + nh, x0:x0 + nw] = resized
        return canvas

    # Smart center crop
    if cur_ar > target_ar:
        crop_w = max(1, int(round(ih * target_ar)))
        x0 = max(0, (iw - crop_w) // 2)
        cropped = img[:, x0:x0 + crop_w]
    else:
        crop_h = max(1, int(round(iw / target_ar)))
        y0 = max(0, (ih - crop_h) // 2)
        cropped = img[y0:y0 + crop_h, :]
    interp = cv2.INTER_AREA if (cropped.shape[1] > tw or cropped.shape[0] > th) else cv2.INTER_LANCZOS4
    return cv2.resize(cropped, (tw, th), interpolation=interp)


def _grabcut_foreground_rgba(img: np.ndarray) -> np.ndarray:
    """Deterministic OpenCV GrabCut foreground extraction (offline heuristic; no external weights)."""
    bgr = img[:, :, :3].copy() if (img.ndim == 3 and img.shape[2] == 4) else (
        cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if img.ndim == 2 else img.copy()
    )
    h, w = bgr.shape[:2]
    if w < 16 or h < 16:
        alpha = np.full((h, w), 255, dtype=np.uint8)
        return np.dstack([bgr, alpha])
    mask = np.zeros((h, w), np.uint8)
    rect = (max(2, w // 12), max(2, h // 12), max(4, w - (w // 6)), max(4, h - (h // 6)))
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(bgr, mask, rect, bgd_model, fgd_model, 3, cv2.GC_INIT_WITH_RECT)
        fg_mask = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
        if int(fg_mask.sum()) == 0:
            fg_mask = np.full((h, w), 255, dtype=np.uint8)
    except Exception:
        fg_mask = np.full((h, w), 255, dtype=np.uint8)
    return np.dstack([bgr, fg_mask])


def process_image_pipeline(
    input_path: str,
    output_path: str,
    operations: Dict[str, Any],
) -> Dict[str, Any]:
    """Execute deterministic multi-stage OpenCV image transforms and encode verified PNG/JPEG/WEBP."""
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Source image missing: {input_path}")
    img = cv2.imread(input_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Unable to decode source image: {input_path}")

    # 1. Crop (pixel bounds {x, y, width, height})
    crop = operations.get("crop")
    if isinstance(crop, dict) and crop.get("width") and crop.get("height"):
        ih, iw = img.shape[:2]
        cx = max(0, min(iw - 1, int(crop.get("x", 0))))
        cy = max(0, min(ih - 1, int(crop.get("y", 0))))
        cw = max(1, min(iw - cx, int(crop["width"])))
        ch = max(1, min(ih - cy, int(crop["height"])))
        img = img[cy:cy + ch, cx:cx + cw]

    # 2. Rotate
    rot = float(operations.get("rotate_deg") or 0.0)
    if abs(rot) > 0.01:
        norm = round(rot) % 360
        if norm == 90:
            img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
        elif norm == 180:
            img = cv2.rotate(img, cv2.ROTATE_180)
        elif norm == 270:
            img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
        else:
            ih, iw = img.shape[:2]
            mat = cv2.getRotationMatrix2D((iw / 2.0, ih / 2.0), -rot, 1.0)
            img = cv2.warpAffine(img, mat, (iw, ih), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # 3. Flip
    flip = str(operations.get("flip") or "none").lower()
    if flip == "horizontal":
        img = cv2.flip(img, 1)
    elif flip == "vertical":
        img = cv2.flip(img, 0)
    elif flip == "both":
        img = cv2.flip(img, -1)

    # 4. Resize or Aspect Ratio Conversion
    aspect_ratio = str(operations.get("aspect_ratio") or "keep")
    if aspect_ratio in IMAGE_ASPECT_RATIOS:
        img = _convert_aspect(img, aspect_ratio, mode=str(operations.get("aspect_mode") or "crop"))
    elif operations.get("resize_width") and operations.get("resize_height"):
        rw = max(16, min(4096, int(operations["resize_width"])))
        rh = max(16, min(4096, int(operations["resize_height"])))
        ih, iw = img.shape[:2]
        interp = cv2.INTER_AREA if (rw < iw and rh < ih) else cv2.INTER_LANCZOS4
        img = cv2.resize(img, (rw, rh), interpolation=interp)

    # 5. Optional deterministic 2x Lanczos Upscale (capped at 4096px)
    if operations.get("upscale_2x"):
        ih, iw = img.shape[:2]
        nw = min(4096, iw * 2)
        nh = min(4096, ih * 2)
        img = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LANCZOS4)

    # 6. Tone, Color & Filter Preset
    img = _apply_tone_and_color(
        img,
        brightness=float(operations.get("brightness") or 0.0),
        contrast=float(operations.get("contrast") or 1.0),
        saturation=float(operations.get("saturation") or 1.0),
        temperature=float(operations.get("temperature") or 0.0),
    )
    img = _apply_filter_preset(
        img,
        filter_preset=str(operations.get("filter_preset") or "none"),
        brand_hex=operations.get("brand_hex"),
    )

    # 7. Optional border-aware foreground matte cut (forces PNG/WEBP alpha output)
    if operations.get("remove_background"):
        img = _grabcut_foreground_rgba(img)

    fmt = str(operations.get("format") or "png").lower().lstrip(".")
    if fmt == "jpg":
        fmt = "jpeg"
    if fmt not in ("png", "jpeg", "webp"):
        raise ValueError(f"Unsupported export format '{fmt}'. Choose png, jpeg, or webp.")

    if fmt == "jpeg" and img.ndim == 3 and img.shape[2] == 4:
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

    quality = max(10, min(100, int(operations.get("quality") or 90)))
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    encode_params = []
    if fmt == "jpeg":
        encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    elif fmt == "webp":
        encode_params = [cv2.IMWRITE_WEBP_QUALITY, quality]
    elif fmt == "png":
        comp = max(0, min(9, round((100 - quality) / 11)))
        encode_params = [cv2.IMWRITE_PNG_COMPRESSION, comp]

    ok, buf = cv2.imencode(f".{fmt}", img, encode_params)
    if not ok:
        raise RuntimeError(f"Failed encoding output image as '.{fmt}'.")
    raw_bytes = buf.tobytes()
    with open(output_path, "wb") as fh:
        fh.write(raw_bytes)

    return {
        "file_path": output_path,
        "format": fmt,
        "width": int(img.shape[1]),
        "height": int(img.shape[0]),
        "channels": 1 if img.ndim == 2 else int(img.shape[2]),
        "file_size_bytes": len(raw_bytes),
        "sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "background_removal_mode": "opencv_grabcut_heuristic" if operations.get("remove_background") else None,
        "upscale_mode": "lanczos_2x_deterministic" if operations.get("upscale_2x") else None,
    }
