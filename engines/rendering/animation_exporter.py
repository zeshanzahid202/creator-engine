"""
Creator Engine — Clean-Room SceneGraph 2D Motion Graphics & Animation Exporter (`engines.rendering.animation_exporter`)
Evaluates SceneGraph v1.0 animation keyframes (x, y, rotation, scaleX, scaleY, opacity, textReveal)
across linear/easeIn/easeOut/easeInOut/bounceOut easings, provides original motion presets, and renders
real playable WebM VP9 video via FFmpeg pipe or animated frame sequence.
"""

from __future__ import annotations

import asyncio
import copy
import hashlib
import math
import os
import subprocess
from typing import Any, Dict, List, Optional

import cv2

from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.reflow.scene_graph import SceneGraphV1, validate_scene_graph
from engines.rendering.creative_renderer import _rasterize_scene_bgr
from engines.rendering.utils.ffmpeg_base import (
    get_ffmpeg_binary,
    get_hardware_profile,
    register_sync_process,
    resolve_codec_profile,
    unregister_sync_process,
)


def apply_easing(t: float, easing: str = "easeInOut") -> float:
    x = max(0.0, min(1.0, float(t)))
    mode = (easing or "linear").strip()
    if mode == "linear":
        return x
    if mode == "easeIn":
        return x * x
    if mode == "easeOut":
        return 1.0 - (1.0 - x) * (1.0 - x)
    if mode == "easeInOut":
        return 2.0 * x * x if x < 0.5 else 1.0 - ((-2.0 * x + 2.0) ** 2) / 2.0
    if mode == "bounceOut":
        n1, d1 = 7.5625, 2.75
        if x < 1.0 / d1:
            return n1 * x * x
        if x < 2.0 / d1:
            x2 = x - 1.5 / d1
            return n1 * x2 * x2 + 0.75
        if x < 2.5 / d1:
            x2 = x - 2.25 / d1
            return n1 * x2 * x2 + 0.9375
        x2 = x - 2.625 / d1
        return n1 * x2 * x2 + 0.984375
    return x


ANIMATION_PRESETS: Dict[str, Dict[str, Any]] = {
    "hero_entrance": {
        "presetId": "hero_entrance",
        "name": "Hero Entrance (Fade + Lift)",
        "durationMs": 2000,
        "tracks": [
            {"targetRole": "headline", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.0, "easing": "easeOut"}, {"timeMs": 600, "value": 1.0, "easing": "easeOut"}]},
            {"targetRole": "headline", "property": "y_offset", "keyframes": [{"timeMs": 0, "value": 42.0, "easing": "easeOut"}, {"timeMs": 650, "value": 0.0, "easing": "easeOut"}]},
            {"targetRole": "cta_container", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.0, "easing": "easeOut"}, {"timeMs": 450, "value": 0.0, "easing": "easeOut"}, {"timeMs": 950, "value": 1.0, "easing": "easeOut"}]},
        ],
    },
    "kinetic_headline": {
        "presetId": "kinetic_headline",
        "name": "Kinetic Headline (Typewriter + CTA Bounce)",
        "durationMs": 2200,
        "tracks": [
            {"targetRole": "headline", "property": "textReveal", "keyframes": [{"timeMs": 0, "value": 0.15, "easing": "linear"}, {"timeMs": 900, "value": 1.0, "easing": "linear"}]},
            {"targetRole": "cta_container", "property": "scaleX", "keyframes": [{"timeMs": 0, "value": 0.85, "easing": "bounceOut"}, {"timeMs": 900, "value": 1.0, "easing": "bounceOut"}]},
        ],
    },
    "pulse_cta": {
        "presetId": "pulse_cta",
        "name": "Pulse Call-to-Action",
        "durationMs": 1800,
        "tracks": [
            {"targetRole": "cta_container", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.72, "easing": "easeInOut"}, {"timeMs": 900, "value": 1.0, "easing": "easeInOut"}, {"timeMs": 1800, "value": 0.72, "easing": "easeInOut"}]},
        ],
    },
    "logo_badge_spin": {
        "presetId": "logo_badge_spin",
        "name": "Logo Reveal & Gentle Spin",
        "durationMs": 1800,
        "tracks": [
            {"targetRole": "brand_logo", "property": "rotation", "keyframes": [{"timeMs": 0, "value": -12.0, "easing": "easeOut"}, {"timeMs": 750, "value": 0.0, "easing": "easeOut"}]},
            {"targetRole": "brand_logo", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.0, "easing": "easeOut"}, {"timeMs": 550, "value": 1.0, "easing": "easeOut"}]},
        ],
    },
    "slide_left_lower_third": {
        "presetId": "slide_left_lower_third",
        "name": "Lower-Third Broadcast Slide",
        "durationMs": 3200,
        "tracks": [
            {"targetRole": "headline", "property": "x_offset", "keyframes": [{"timeMs": 0, "value": -140.0, "easing": "easeOut"}, {"timeMs": 600, "value": 0.0, "easing": "easeOut"}, {"timeMs": 2600, "value": 0.0, "easing": "linear"}, {"timeMs": 3200, "value": -140.0, "easing": "easeIn"}]},
            {"targetRole": "headline", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.0, "easing": "easeOut"}, {"timeMs": 450, "value": 1.0, "easing": "easeOut"}]},
        ],
    },
    "zoom_spotlight": {
        "presetId": "zoom_spotlight",
        "name": "Hero Zoom Spotlight",
        "durationMs": 2400,
        "tracks": [
            {"targetRole": "hero_media", "property": "scaleX", "keyframes": [{"timeMs": 0, "value": 0.86, "easing": "easeOut"}, {"timeMs": 1200, "value": 1.04, "easing": "easeInOut"}]},
            {"targetRole": "hero_media", "property": "scaleY", "keyframes": [{"timeMs": 0, "value": 0.86, "easing": "easeOut"}, {"timeMs": 1200, "value": 1.04, "easing": "easeInOut"}]},
            {"targetRole": "headline", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.0, "easing": "linear"}, {"timeMs": 700, "value": 1.0, "easing": "easeOut"}]},
        ],
    },
    "editorial_stagger": {
        "presetId": "editorial_stagger",
        "name": "Editorial Staggered Hierarchy",
        "durationMs": 2600,
        "tracks": [
            {"targetRole": "kicker", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.0, "easing": "easeOut"}, {"timeMs": 400, "value": 1.0, "easing": "easeOut"}]},
            {"targetRole": "headline", "property": "y_offset", "keyframes": [{"timeMs": 150, "value": 36.0, "easing": "easeOut"}, {"timeMs": 850, "value": 0.0, "easing": "easeOut"}]},
            {"targetRole": "headline", "property": "opacity", "keyframes": [{"timeMs": 150, "value": 0.0, "easing": "easeOut"}, {"timeMs": 700, "value": 1.0, "easing": "easeOut"}]},
            {"targetRole": "subtext", "property": "opacity", "keyframes": [{"timeMs": 450, "value": 0.0, "easing": "easeOut"}, {"timeMs": 1100, "value": 1.0, "easing": "easeOut"}]},
        ],
    },
    "blur_reveal_title": {
        "presetId": "blur_reveal_title",
        "name": "Cinema Opener Reveal",
        "durationMs": 2500,
        "tracks": [
            {"targetRole": "headline", "property": "opacity", "keyframes": [{"timeMs": 0, "value": 0.0, "easing": "easeInOut"}, {"timeMs": 950, "value": 1.0, "easing": "easeOut"}]},
            {"targetRole": "headline", "property": "scaleX", "keyframes": [{"timeMs": 0, "value": 1.12, "easing": "easeOut"}, {"timeMs": 950, "value": 1.0, "easing": "easeOut"}]},
        ],
    },
    "outro_endscreen_cards": {
        "presetId": "outro_endscreen_cards",
        "name": "Outro Endscreen Cards",
        "durationMs": 3200,
        "tracks": [
            {"targetRole": "hero_media", "property": "y_offset", "keyframes": [{"timeMs": 0, "value": 48.0, "easing": "easeOut"}, {"timeMs": 750, "value": 0.0, "easing": "easeOut"}]},
            {"targetRole": "cta_container", "property": "scaleX", "keyframes": [{"timeMs": 500, "value": 0.88, "easing": "bounceOut"}, {"timeMs": 1400, "value": 1.0, "easing": "bounceOut"}]},
        ],
    },
}


def build_animations_for_scene(scene_dict: Dict[str, Any], preset_id: str) -> List[Dict[str, Any]]:
    preset = ANIMATION_PRESETS.get(preset_id)
    if not preset:
        raise ValueError(f"Unknown animation preset '{preset_id}'.")
    role_to_ids: Dict[str, List[str]] = {}
    for lyr in scene_dict.get("layers", []):
        role_to_ids.setdefault(str(lyr.get("role", "")), []).append(str(lyr["id"]))
    fallback_id = str(scene_dict["layers"][0]["id"]) if scene_dict.get("layers") else "layer_0"

    tracks: List[Dict[str, Any]] = []
    for item in preset["tracks"]:
        ids = role_to_ids.get(item["targetRole"]) or [fallback_id]
        for lid in ids:
            tracks.append(
                {
                    "layerId": lid,
                    "property": item["property"],
                    "keyframes": copy.deepcopy(item["keyframes"]),
                }
            )
    return tracks


def _interpolate_track(keyframes: List[Dict[str, Any]], time_ms: float) -> Optional[float]:
    if not keyframes:
        return None
    pts = sorted(keyframes, key=lambda k: float(k.get("timeMs", 0.0)))
    if time_ms <= float(pts[0]["timeMs"]):
        return float(pts[0]["value"])
    if time_ms >= float(pts[-1]["timeMs"]):
        return float(pts[-1]["value"])
    for idx in range(len(pts) - 1):
        a = pts[idx]
        b = pts[idx + 1]
        t0, t1 = float(a["timeMs"]), float(b["timeMs"])
        if t0 <= time_ms <= t1:
            span = max(1e-6, t1 - t0)
            u = apply_easing((time_ms - t0) / span, str(b.get("easing") or a.get("easing") or "linear"))
            return float(a["value"]) + (float(b["value"]) - float(a["value"])) * u
    return float(pts[-1]["value"])


def evaluate_scene_at_time(scene_input: Dict[str, Any], time_ms: float) -> SceneGraphV1:
    """Apply active animation tracks onto a scene copy at timestamp `time_ms`."""
    raw = copy.deepcopy(scene_input)
    tracks = raw.get("animations") or []
    layer_by_id = {str(lyr["id"]): lyr for lyr in raw.get("layers", [])}

    for trk in tracks:
        lid = str(trk.get("layerId", ""))
        prop = str(trk.get("property", ""))
        lyr = layer_by_id.get(lid)
        if not lyr:
            continue
        val = _interpolate_track(trk.get("keyframes") or [], time_ms)
        if val is None:
            continue
        geom = lyr.setdefault("geometry", {})
        if prop in ("x", "y", "rotation"):
            geom[prop] = float(val)
        elif prop == "y_offset":
            geom["y"] = float(geom.get("y", 0.0)) + float(val)
        elif prop == "x_offset":
            geom["x"] = float(geom.get("x", 0.0)) + float(val)
        elif prop == "opacity":
            geom["opacity"] = max(0.0, min(1.0, float(val)))
        elif prop in ("scaleX", "scaleY"):
            s = max(0.05, min(5.0, float(val)))
            orig_w = float(geom.get("width", 100.0))
            orig_h = float(geom.get("height", 100.0))
            if prop == "scaleX":
                new_w = max(4.0, orig_w * s)
                geom["x"] = float(geom.get("x", 0.0)) + (orig_w - new_w) / 2.0
                geom["width"] = new_w
            else:
                new_h = max(4.0, orig_h * s)
                geom["y"] = float(geom.get("y", 0.0)) + (orig_h - new_h) / 2.0
                geom["height"] = new_h
        elif prop == "textReveal":
            txt = str((lyr.get("content") or {}).get("text") or "")
            ratio = max(0.0, min(1.0, float(val)))
            keep_n = max(1 if ratio > 0 else 0, int(math.ceil(len(txt) * ratio)))
            lyr.setdefault("content", {})["text"] = txt[:keep_n]

    return validate_scene_graph(raw)


async def export_animated_scene(
    scene_input: Dict[str, Any],
    output_path: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
    duration_ms: int = 2000,
    fps: int = 15,
    max_width: int = 720,
    quality_preset: Optional[str] = None,
) -> Dict[str, Any]:
    """Render interpolated SceneGraph animation frames to playable royalty-free WebM VP9 (or WebP fallback)."""
    hw = get_hardware_profile()
    eff_quality = (quality_preset or hw["default_quality_preset"] or "balanced").strip().lower()
    dur = max(500, min(10000, int(duration_ms)))
    target_fps = max(8, min(18 if eff_quality in ("low", "preview") else 30, int(fps)))
    total_frames = min(300, max(8, int(round((dur / 1000.0) * target_fps))))
    eff_max_width = min(max_width, 540) if eff_quality in ("low", "preview") else max_width
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    base_scene = validate_scene_graph(scene_input)
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )

    src_w, src_h = base_scene.canvas.width, base_scene.canvas.height
    scale = min(1.0, eff_max_width / float(max(src_w, 1)))
    out_w = max(64, (int(round(src_w * scale)) // 2) * 2)
    out_h = max(64, (int(round(src_h * scale)) // 2) * 2)

    ffmpeg_bin = get_ffmpeg_binary()
    profile = resolve_codec_profile(
        output_path,
        preset="faster",
        crf=26,
        audio_bitrate="96k",
        quality_preset=eff_quality,
    )

    # Render frames in a threadpool and pipe raw BGR24 frames into FFmpeg (silent VP9 WebM)
    def _render_and_encode() -> None:
        v_only_args = []
        skip_next = False
        for arg in profile.output_args:
            if skip_next:
                skip_next = False
                continue
            if arg in ("-c:a", "-b:a", "-ar", "-ac"):
                skip_next = True
                continue
            v_only_args.append(arg)

        cmd = [
            ffmpeg_bin,
            "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "bgr24",
            "-s", f"{out_w}x{out_h}",
            "-r", str(target_fps),
            "-i", "-",
            "-an",
            *v_only_args,
            output_path,
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        register_sync_process(proc)
        assert proc.stdin is not None
        try:
            for idx in range(total_frames):
                t_ms = (idx / max(1, total_frames - 1)) * dur
                frame_scene = evaluate_scene_at_time(scene_input, t_ms)
                bgr = _rasterize_scene_bgr(frame_scene, brand_dna=brand_dna, asset_paths=asset_paths)
                if bgr.shape[1] != out_w or bgr.shape[0] != out_h:
                    bgr = cv2.resize(bgr, (out_w, out_h), interpolation=cv2.INTER_AREA)
                proc.stdin.write(bgr.tobytes())
            proc.stdin.close()
            proc.stdin = None
            _, stderr_b = proc.communicate(timeout=180)
            if proc.returncode != 0:
                raise RuntimeError(f"FFmpeg animated WebM encode failed: {stderr_b.decode('utf-8', errors='replace')[-400:]}")
        except Exception:
            if proc.poll() is None:
                try:
                    proc.kill()
                except Exception:
                    pass
            if os.path.isfile(output_path):
                try:
                    os.remove(output_path)
                except OSError:
                    pass
            raise
        finally:
            if proc.stdin is not None:
                try:
                    proc.stdin.close()
                except Exception:
                    pass
            unregister_sync_process(proc)

    await asyncio.to_thread(_render_and_encode)

    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError("Animated video export produced an empty file.")

    h = hashlib.sha256()
    with open(output_path, "rb") as fh:
        while chunk := fh.read(65536):
            h.update(chunk)

    return {
        "file_path": output_path,
        "format": profile.container,
        "video_codec": profile.video_codec,
        "width": out_w,
        "height": out_h,
        "duration_ms": dur,
        "fps": target_fps,
        "frame_count": total_frames,
        "file_size_bytes": os.path.getsize(output_path),
        "sha256": h.hexdigest(),
    }
