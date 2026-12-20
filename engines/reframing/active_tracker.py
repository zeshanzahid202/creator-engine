"""
UniEraX Creator Engine — Active Subject Tracking & Smart Reframer
Uses OpenCV face/motion/gradient saliency + PySceneDetect shot-boundary cuts
with EMA camera smoothing and FFmpeg dynamic piecewise crop filter scripts.
"""

from __future__ import annotations

import logging
import os
import tempfile
from typing import Any, Callable, Dict, List, Optional, Tuple

import cv2
import numpy as np

from engines.rendering.utils.ffmpeg_base import resolve_codec_profile, run_ffmpeg

logger = logging.getLogger("unierax.reframing.active_tracker")

ASPECT_TARGETS: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "16:9": (1920, 1080),
    "1.91:1": (1200, 628),
}


def _even(value: int) -> int:
    val = max(2, int(value))
    return val if val % 2 == 0 else val - 1


def _detect_shot_boundaries(input_path: str, duration: float) -> List[Tuple[float, float]]:
    """Detect shot boundaries using PySceneDetect ContentDetector; returns (start_sec, end_sec) intervals."""
    if duration <= 0.4:
        return [(0.0, max(0.1, duration))]
    try:
        from scenedetect import ContentDetector, detect

        scenes = detect(input_path, ContentDetector(threshold=27.0))
        if scenes:
            bounds: List[Tuple[float, float]] = []
            for start_tc, end_tc in scenes:
                s = float(start_tc.get_seconds())
                e = float(end_tc.get_seconds())
                if e > s + 0.05:
                    bounds.append((s, e))
            if bounds:
                return bounds
    except Exception as exc:
        logger.debug("PySceneDetect fallback to single shot for %s: %s", input_path, exc)
    return [(0.0, duration)]


def _load_face_cascades() -> Tuple[Optional[cv2.CascadeClassifier], Optional[cv2.CascadeClassifier]]:
    haar_dir = getattr(cv2.data, "haarcascades", "")
    frontal = None
    profile = None
    if haar_dir:
        f_path = os.path.join(haar_dir, "haarcascade_frontalface_default.xml")
        p_path = os.path.join(haar_dir, "haarcascade_profileface.xml")
        if os.path.isfile(f_path):
            frontal = cv2.CascadeClassifier(f_path)
        if os.path.isfile(p_path):
            profile = cv2.CascadeClassifier(p_path)
    return frontal, profile


def _estimate_frame_focus(
    frame_bgr: np.ndarray,
    prev_gray: Optional[np.ndarray],
    frontal_cascade: Optional[cv2.CascadeClassifier],
    profile_cascade: Optional[cv2.CascadeClassifier],
) -> Tuple[float, float, str, np.ndarray]:
    """
    Estimate normalized focal point (cx, cy in [0, 1]) via:
    1) Haar face detection (largest salient face, eye-level slightly above box center)
    2) Motion + spatial Laplacian saliency centroid
    3) Rule-of-thirds fallback center (0.5, 0.44)
    """
    h, w = frame_bgr.shape[:2]
    gray = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2GRAY)

    scale = 1.0
    detect_gray = gray
    if w > 640:
        scale = 640.0 / float(w)
        detect_gray = cv2.resize(gray, (640, max(2, int(h * scale))))

    eq_gray = cv2.equalizeHist(detect_gray)
    dh, dw = eq_gray.shape[:2]

    faces = None
    if frontal_cascade is not None and not frontal_cascade.empty():
        faces = frontal_cascade.detectMultiScale(
            eq_gray, scaleFactor=1.15, minNeighbors=4, minSize=(max(20, dw // 16), max(20, dh // 16))
        )
    if (faces is None or len(faces) == 0) and profile_cascade is not None and not profile_cascade.empty():
        faces = profile_cascade.detectMultiScale(
            eq_gray, scaleFactor=1.15, minNeighbors=4, minSize=(max(20, dw // 16), max(20, dh // 16))
        )

    if faces is not None and len(faces) > 0:
        # Largest area face dominates focus
        best = max(faces, key=lambda box: int(box[2]) * int(box[3]))
        fx, fy, fw, fh = best
        cx = (fx + fw * 0.5) / float(dw)
        cy = (fy + fh * 0.46) / float(dh)
        return float(np.clip(cx, 0.05, 0.95)), float(np.clip(cy, 0.05, 0.95)), "face_haar", gray

    # Secondary: Laplacian edge magnitude + temporal motion energy centroid
    small_gray = detect_gray if detect_gray.shape[1] <= 320 else cv2.resize(detect_gray, (160, max(2, int(dh * (160.0 / dw)))))
    lap = np.abs(cv2.Laplacian(small_gray, cv2.CV_32F))

    if prev_gray is not None:
        prev_small = (
            prev_gray
            if prev_gray.shape == small_gray.shape
            else cv2.resize(prev_gray, (small_gray.shape[1], small_gray.shape[0]))
        )
        motion = cv2.absdiff(small_gray, prev_small).astype(np.float32)
        energy = lap * 0.45 + motion * 0.55
    else:
        energy = lap

    total = float(np.sum(energy))
    if total > 500.0:
        yy, xx = np.mgrid[0 : energy.shape[0], 0 : energy.shape[1]]
        cx = float(np.sum(xx * energy) / total) / float(energy.shape[1])
        cy = float(np.sum(yy * energy) / total) / float(energy.shape[0])
        method = "motion_saliency" if prev_gray is not None else "edge_saliency"
        return float(np.clip(cx, 0.1, 0.9)), float(np.clip(cy, 0.1, 0.9)), method, gray

    return 0.5, 0.44, "center_fallback", gray


def analyze_subject_trajectory(
    input_path: str,
    sample_fps: float = 2.5,
    max_samples: int = 240,
) -> Dict[str, Any]:
    """
    Analyze video shot cuts and subject focal trajectory (cx, cy normalized).
    Returns geometry, shots, smoothed samples, and detection diagnostics.
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input video not found for tracking: {input_path}")

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"OpenCV could not open video: {input_path}")

    try:
        src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
        fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
        if fps <= 0.0 or fps > 240.0:
            fps = 30.0
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        duration = float(frame_count / fps) if frame_count > 0 else 1.0
        if src_w < 2 or src_h < 2:
            raise RuntimeError(f"Invalid video dimensions {src_w}x{src_h} for {input_path}")

        shots = _detect_shot_boundaries(input_path, duration)
        frontal_cascade, profile_cascade = _load_face_cascades()

        # Allocate timestamps inside each shot so cuts always get clean entry keyframes
        sample_plan: List[Tuple[float, int]] = []
        eff_step = max(0.25, 1.0 / max(0.5, sample_fps))
        per_shot_budget = max(1, max_samples // max(1, len(shots)))
        for shot_idx, (s_start, s_end) in enumerate(shots):
            shot_len = max(0.05, s_end - s_start)
            step = max(eff_step, shot_len / float(per_shot_budget))
            t = s_start
            while t < s_end - 0.04 and len(sample_plan) < max_samples:
                sample_plan.append((round(t, 3), shot_idx))
                t += step
        if not sample_plan:
            sample_plan.append((0.0, 0))

        raw_samples: List[Dict[str, Any]] = []
        method_counts: Dict[str, int] = {}
        prev_gray_by_shot: Optional[np.ndarray] = None
        last_shot = -1

        for t_sec, shot_idx in sample_plan:
            if shot_idx != last_shot:
                prev_gray_by_shot = None
                last_shot = shot_idx
            frame_idx = min(max(0, int(round(t_sec * fps))), max(0, frame_count - 1))
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ok, frame = cap.read()
            if not ok or frame is None:
                continue
            fx, fy, method, cur_gray = _estimate_frame_focus(
                frame, prev_gray_by_shot, frontal_cascade, profile_cascade
            )
            prev_gray_by_shot = cur_gray
            method_counts[method] = method_counts.get(method, 0) + 1
            raw_samples.append({
                "t": t_sec,
                "shot_idx": shot_idx,
                "fx": fx,
                "fy": fy,
                "method": method,
            })

        if not raw_samples:
            raw_samples = [{"t": 0.0, "shot_idx": 0, "fx": 0.5, "fy": 0.44, "method": "center_fallback"}]
            method_counts["center_fallback"] = 1

        # Intra-shot EMA smoothing + deadzone damping; reset on shot cut
        smoothed: List[Dict[str, Any]] = []
        alpha = 0.28
        deadzone = 0.025
        cur_fx = raw_samples[0]["fx"]
        cur_fy = raw_samples[0]["fy"]
        cur_shot = raw_samples[0]["shot_idx"]

        for item in raw_samples:
            if item["shot_idx"] != cur_shot:
                cur_shot = item["shot_idx"]
                cur_fx = item["fx"]
                cur_fy = item["fy"]
            else:
                if abs(item["fx"] - cur_fx) > deadzone:
                    cur_fx = (1.0 - alpha) * cur_fx + alpha * item["fx"]
                if abs(item["fy"] - cur_fy) > deadzone:
                    cur_fy = (1.0 - alpha) * cur_fy + alpha * item["fy"]
            smoothed.append({
                "t": item["t"],
                "shot_idx": item["shot_idx"],
                "fx": round(float(cur_fx), 4),
                "fy": round(float(cur_fy), 4),
                "method": item["method"],
            })

        return {
            "width": src_w,
            "height": src_h,
            "fps": round(fps, 3),
            "duration": round(duration, 3),
            "shots": [{"start": round(s, 3), "end": round(e, 3)} for s, e in shots],
            "samples": smoothed,
            "face_detections": method_counts.get("face_haar", 0),
            "method_breakdown": method_counts,
        }
    finally:
        cap.release()


def _compute_crop_box(src_w: int, src_h: int, target_aspect: str) -> Tuple[int, int, int, int]:
    if target_aspect not in ASPECT_TARGETS:
        raise ValueError(f"Unsupported target aspect ratio: {target_aspect}")
    tgt_w, tgt_h = ASPECT_TARGETS[target_aspect]
    src_ratio = float(src_w) / float(src_h)
    tgt_ratio = float(tgt_w) / float(tgt_h)

    if abs(src_ratio - tgt_ratio) < 0.01:
        return src_w, src_h, tgt_w, tgt_h
    if src_ratio > tgt_ratio:
        crop_h = _even(src_h)
        crop_w = min(_even(src_w), max(16, _even(round(crop_h * tgt_ratio))))
    else:
        crop_w = _even(src_w)
        crop_h = min(_even(src_h), max(16, _even(round(crop_w / tgt_ratio))))
    return crop_w, crop_h, tgt_w, tgt_h


def _build_piecewise_axis_expr(
    coords: List[Tuple[float, int, int]],  # (t_sec, shot_idx, pos_px)
    duration: float,
    max_pos: int,
) -> str:
    """
    Build a flat (non-nested) piecewise-linear FFmpeg crop axis expression clamped to [0, max_pos].
    Adjacent intervals within <= 4px change are coalesced cleanly; shot cuts snap immediately.
    """
    if max_pos <= 0 or not coords:
        return "0"

    # Compress stationary consecutive samples in same shot and cap piecewise terms for fast universal `-vf` parsing
    compact: List[Tuple[float, int, int]] = [coords[0]]
    for pt in coords[1:]:
        prev_t, prev_shot, prev_p = compact[-1]
        if pt[1] == prev_shot and abs(pt[2] - prev_p) <= 6:
            continue
        compact.append(pt)
    if len(compact) > 24:
        step = max(1, len(compact) // 24)
        compact = compact[::step][:24]

    if len(compact) == 1:
        return str(max(0, min(max_pos, compact[0][2])))

    terms_list: List[str] = []
    n = len(compact)
    for idx in range(n):
        t0, shot0, p0 = compact[idx]
        p0 = max(0, min(max_pos, p0))
        if idx == n - 1:
            terms_list.append(f"gte(t,{t0:.3f})*{p0}")
        else:
            t1, shot1, p1 = compact[idx + 1]
            p1 = max(0, min(max_pos, p1))
            dt = max(0.01, t1 - t0)
            if shot0 != shot1 or p0 == p1:
                body = f"{p0}"
            else:
                slope = (p1 - p0) / dt
                body = f"({p0}{slope:+.3f}*(t-{t0:.3f}))"
            terms_list.append(f"gte(t,{t0:.3f})*lt(t,{t1:.3f})*{body}")

    # Guarantee time < compact[0].t uses compact[0].p
    first_t, _, first_p = compact[0]
    if first_t > 0.001:
        terms_list.insert(0, f"lt(t,{first_t:.3f})*{max(0, min(max_pos, first_p))}")

    expr = "+".join(terms_list)
    return f"clip({expr},0,{max_pos})"


def _escape_filter_path(path: str) -> str:
    norm = os.path.abspath(path).replace("\\", "/")
    return norm.replace(":", "\\:").replace("'", "\\'")


async def convert_active_reframe(
    input_path: str,
    output_path: str,
    target_aspect: str = "9:16",
    sample_fps: float = 2.5,
    subtitle_path: Optional[str] = None,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
) -> Dict[str, Any]:
    """
    Execute active subject-tracked reframing via OpenCV + PySceneDetect + FFmpeg crop filter script.
    Optionally burns in an ASS/SRT subtitle file in the same pass.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    analysis = analyze_subject_trajectory(input_path, sample_fps=sample_fps)

    src_w = int(analysis["width"])
    src_h = int(analysis["height"])
    crop_w, crop_h, tgt_w, tgt_h = _compute_crop_box(src_w, src_h, target_aspect)

    max_x = max(0, src_w - crop_w)
    max_y = max(0, src_h - crop_h)

    x_pts: List[Tuple[float, int, int]] = []
    y_pts: List[Tuple[float, int, int]] = []
    for s in analysis["samples"]:
        cx_px = float(s["fx"]) * src_w
        cy_px = float(s["fy"]) * src_h
        x0 = max(0, min(max_x, int(round(cx_px - crop_w * 0.5))))
        y0 = max(0, min(max_y, int(round(cy_px - crop_h * 0.5))))
        x_pts.append((float(s["t"]), int(s["shot_idx"]), x0))
        y_pts.append((float(s["t"]), int(s["shot_idx"]), y0))

    filters: List[str] = []
    if crop_w < src_w or crop_h < src_h:
        expr_x = _build_piecewise_axis_expr(x_pts, analysis["duration"], max_x)
        expr_y = _build_piecewise_axis_expr(y_pts, analysis["duration"], max_y)
        filters.append(f"crop=w={crop_w}:h={crop_h}:x='{expr_x}':y='{expr_y}'")

    filters.append(f"scale={tgt_w}:{tgt_h}:flags=lanczos")
    filters.append("setsar=1")

    if subtitle_path and os.path.isfile(subtitle_path):
        escaped_sub = _escape_filter_path(subtitle_path)
        sub_ext = os.path.splitext(subtitle_path)[1].lower()
        sub_filter = "ass" if sub_ext == ".ass" else "subtitles"
        filters.append(f"{sub_filter}=filename='{escaped_sub}'")

    filter_chain = ",".join(filters)
    profile = resolve_codec_profile(output_path=output_path, preset="fast", crf=21)

    args = [
        "-y",
        "-i", input_path,
        "-vf", filter_chain,
        "-map", "0:v:0",
        "-map", "0:a?",
        *profile.output_args,
        output_path,
    ]
    res = await run_ffmpeg(args, timeout=300.0, progress_callback=progress_callback)
    if res.returncode != 0 or not os.path.isfile(output_path) or os.path.getsize(output_path) < 128:
        raise RuntimeError(f"Active reframe FFmpeg failed (rc={res.returncode}): {res.stderr[-500:]}")

    return {
        "output_path": output_path,
        "target_aspect": target_aspect,
        "crop_box": f"{crop_w}x{crop_h}",
        "output_resolution": f"{tgt_w}x{tgt_h}",
        "shot_count": len(analysis["shots"]),
        "sample_count": len(analysis["samples"]),
        "face_detections": analysis["face_detections"],
        "method_breakdown": analysis["method_breakdown"],
        "subtitles_burned": bool(subtitle_path and os.path.isfile(subtitle_path)),
    }
