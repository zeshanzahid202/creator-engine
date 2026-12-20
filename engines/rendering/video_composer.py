"""
Creator Engine — Multi-Clip Video Timeline & Effects Composer (`engines.rendering.video_composer`)
Supports ordered clip sequencing, clip trimming, speed ramping curves, camera motion effects,
spatial blur/vignette, cinematic LUT color presets, 26 FFmpeg xfade transitions (Crossfade, Slide,
Zoom, Wipe, Blur, Color), animated text badges, branded ASS kinetic captions, and WebM/MP4 export.
"""

from __future__ import annotations

import asyncio
import os
import tempfile
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from engines.rendering.probe.prober import probe_media_file
from engines.rendering.utils.ffmpeg_base import (
    get_ffmpeg_binary,
    get_hardware_profile,
    resolve_codec_profile,
    run_async_command,
)

ASPECT_EXPORT_DIMS: Dict[str, Tuple[int, int]] = {
    "16:9": (1280, 720),
    "9:16": (720, 1280),
    "1:1": (720, 720),
    "4:5": (720, 900),
    "1.91:1": (1200, 628),
}

VIDEO_TRANSITION_CATALOG: List[Dict[str, str]] = [
    {"id": "fade", "label": "Crossfade", "category": "Crossfade"},
    {"id": "dissolve", "label": "Film Dissolve", "category": "Crossfade"},
    {"id": "fadefast", "label": "Fast Crossfade", "category": "Crossfade"},
    {"id": "fadeslow", "label": "Slow Crossfade", "category": "Crossfade"},
    {"id": "slideleft", "label": "Slide Left", "category": "Slide"},
    {"id": "slideright", "label": "Slide Right", "category": "Slide"},
    {"id": "slideup", "label": "Slide Up", "category": "Slide"},
    {"id": "slidedown", "label": "Slide Down", "category": "Slide"},
    {"id": "smoothleft", "label": "Smooth Push Left", "category": "Slide"},
    {"id": "smoothright", "label": "Smooth Push Right", "category": "Slide"},
    {"id": "zoomin", "label": "Zoom Punch In", "category": "Zoom"},
    {"id": "circleopen", "label": "Radial Zoom Open", "category": "Zoom"},
    {"id": "circleclose", "label": "Radial Zoom Close", "category": "Zoom"},
    {"id": "radial", "label": "Clock Radial Reveal", "category": "Zoom"},
    {"id": "wipeleft", "label": "Wipe Left", "category": "Wipe"},
    {"id": "wiperight", "label": "Wipe Right", "category": "Wipe"},
    {"id": "wipeup", "label": "Wipe Up", "category": "Wipe"},
    {"id": "wipedown", "label": "Wipe Down", "category": "Wipe"},
    {"id": "wipetl", "label": "Diagonal Wipe TL", "category": "Wipe"},
    {"id": "wipebr", "label": "Diagonal Wipe BR", "category": "Wipe"},
    {"id": "horzopen", "label": "Center Shutter Split", "category": "Wipe"},
    {"id": "vertopen", "label": "Vertical Curtain Split", "category": "Wipe"},
    {"id": "hblur", "label": "Whip Blur Transition", "category": "Blur"},
    {"id": "fadeblack", "label": "Dip to Black (Color)", "category": "Color"},
    {"id": "fadewhite", "label": "Flash to White (Color)", "category": "Color"},
    {"id": "fadegrays", "label": "Monochrome Desaturate", "category": "Color"},
]

VALID_XFADE_IDS = {t["id"] for t in VIDEO_TRANSITION_CATALOG}

SPEED_RAMP_PRESETS: List[Dict[str, Any]] = [
    {"id": "constant", "label": "Constant Clip Speed", "description": "Uniform playback rate defined on each clip.", "effective_scale": 1.0},
    {"id": "hero_slowmo", "label": "Hero Slow-Mo Sandwich", "description": "Fast rush entry (1.5x), dreamy center slow motion (0.6x), crisp snap exit (1.4x).", "effective_scale": 1.08},
    {"id": "ramp_in_fast", "label": "Fast Entry -> Smooth Settle", "description": "High-energy 1.8x speed-in tapering down into normal narrative pace.", "effective_scale": 0.94},
    {"id": "ramp_out_fast", "label": "Steady -> Speed-Ramp Exit", "description": "Balanced storytelling opening accelerating rapidly out to the cut.", "effective_scale": 0.94},
    {"id": "pulse_ramp", "label": "Beat-Synced Velocity Pulse", "description": "Sinusoidal speed breath timed to accentuate rhythmic edits.", "effective_scale": 1.0},
]

MOTION_EFFECT_PRESETS: List[Dict[str, str]] = [
    {"id": "none", "label": "Locked Tripod (None)", "description": "Static frame crop without procedural camera motion."},
    {"id": "ken_burns_in", "label": "Ken Burns Slow Push-In", "description": "Smooth cinematic zoom pushing inward toward subject center."},
    {"id": "ken_burns_out", "label": "Ken Burns Reveal Pull-Out", "description": "Starts tight on detail and pulls wide across the frame."},
    {"id": "pan_left", "label": "Camera Track Left", "description": "Smooth horizontal camera pan gliding right-to-left."},
    {"id": "pan_right", "label": "Camera Track Right", "description": "Smooth horizontal camera pan gliding left-to-right."},
    {"id": "pulse_zoom", "label": "Rhythmic Breath Zoom", "description": "Gentle musical focal breathing around frame center."},
]

BLUR_MODE_PRESETS: List[Dict[str, str]] = [
    {"id": "none", "label": "Crisp Sharp (No Blur)", "description": "Full optical detail preservation."},
    {"id": "gaussian", "label": "Cinema Gaussian Soften", "description": "Uniform atmospheric optical lens soften across the canvas."},
    {"id": "box", "label": "Dreamy Fast Box Blur", "description": "Creamy box-averaged background blur ideal under heavy titles."},
    {"id": "vignette_soft", "label": "Spotlight Vignette Falloff", "description": "Darkens perimeter edges smoothly to draw eye to subject."},
]

CINEMATIC_COLOR_PRESETS: List[Dict[str, Any]] = [
    {"id": "none", "label": "Natural Neutral", "swatch": "#64748B", "description": "Zero color grading curve; preserves original tones."},
    {"id": "cinema_teal_orange", "label": "Teal & Orange Blockbuster", "swatch": "#0891B2", "description": "Cool cyan shadows paired with rich amber skin-tone highlights."},
    {"id": "noir_monochrome", "label": "Silver Halide Noir B&W", "swatch": "#18181B", "description": "High-contrast monochrome film stock with gentle edge vignette."},
    {"id": "warm_kodak_film", "label": "Warm Analog Gold", "swatch": "#D97706", "description": "Golden nostalgic warmth with lush midtone saturation."},
    {"id": "nordic_cool_slate", "label": "Nordic Slate Minimal", "swatch": "#3B82F6", "description": "Clean cool steel architectural cast with restrained saturation."},
    {"id": "vivid_commercial", "label": "Punchy Commercial Pop", "swatch": "#EC4899", "description": "Vibrant product-grade contrast and saturated primaries."},
    {"id": "vintage_matte", "label": "Editorial Lifted Matte", "swatch": "#A16207", "description": "Faded organic shadow lift with warm parchment undertones."},
]

TEXT_ANIMATION_PRESETS: List[Dict[str, str]] = [
    {"id": "static_bottom", "label": "Clean Bottom Anchor"},
    {"id": "slide_up_reveal", "label": "Smooth Slide-Up Reveal"},
    {"id": "slide_left_lower_third", "label": "Lower-Third Sweep In"},
    {"id": "fade_scale_center", "label": "Center Stage Fade-In"},
    {"id": "kinetic_bounce", "label": "Kinetic Spring Bounce"},
]


def list_video_effects_catalog() -> Dict[str, Any]:
    from engines.captions.ass_generator import CAPTION_PRESETS

    return {
        "transitions": VIDEO_TRANSITION_CATALOG,
        "speed_ramps": SPEED_RAMP_PRESETS,
        "motion_effects": MOTION_EFFECT_PRESETS,
        "blur_modes": BLUR_MODE_PRESETS,
        "color_presets": CINEMATIC_COLOR_PRESETS,
        "text_animations": TEXT_ANIMATION_PRESETS,
        "caption_styles": [
            {"id": k, "label": k.replace("_", " ").title(), "primary": v["primary"], "secondary": v["secondary"]}
            for k, v in CAPTION_PRESETS.items()
        ],
    }


def _render_text_badge_png(text: str, target_w: int, out_png: str) -> str:
    """Create a transparent RGBA banner PNG with OpenCV for crisp FFmpeg overlay without fontconfig."""
    w = max(320, min(target_w - 64, 960))
    h = 92
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, 0] = 16
    rgba[:, :, 1] = 17
    rgba[:, :, 2] = 24
    rgba[:, :, 3] = 215
    rgba[0:6, :, 0] = 255
    rgba[0:6, :, 1] = 87
    rgba[0:6, :, 2] = 0
    rgba[0:6, :, 3] = 255

    clean = " ".join(text.strip().split())[:64]
    cv2.putText(
        rgba,
        clean,
        (24, 58),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.95,
        (245, 246, 250, 255),
        2,
        cv2.LINE_AA,
    )
    ok, buf = cv2.imencode(".png", rgba)
    if not ok:
        raise RuntimeError("Failed encoding RGBA text overlay badge.")
    with open(out_png, "wb") as fh:
        fh.write(buf.tobytes())
    return out_png


def _build_pts_filter(speed: float, speed_ramp: str, raw_dur: float) -> Tuple[str, float]:
    d = max(0.3, float(raw_dur))
    ramp = (speed_ramp or "constant").strip().lower()
    if ramp == "hero_slowmo":
        # Monotonic PREV_OUTPTS ramp: fast entry -> slow center -> fast exit
        expr = f"if(eq(N,0),0,PREV_OUTPTS+(PTS-PREV_INPTS)*(if(lt(T,{d*0.30:.3f}),0.65,if(lt(T,{d*0.75:.3f}),1.65,0.70))/{speed:.3f}))"
        return f"setpts='{expr}',", (d * 1.12) / speed
    if ramp == "ramp_in_fast":
        expr = f"if(eq(N,0),0,PREV_OUTPTS+(PTS-PREV_INPTS)*(if(lt(T,{d*0.42:.3f}),0.55,1.20)/{speed:.3f}))"
        return f"setpts='{expr}',", (d * 0.93) / speed
    if ramp == "ramp_out_fast":
        expr = f"if(eq(N,0),0,PREV_OUTPTS+(PTS-PREV_INPTS)*(if(lt(T,{d*0.60:.3f}),1.20,0.55)/{speed:.3f}))"
        return f"setpts='{expr}',", (d * 0.94) / speed
    if ramp == "pulse_ramp":
        expr = f"if(eq(N,0),0,PREV_OUTPTS+(PTS-PREV_INPTS)*((0.72+0.56*abs(sin(T*2.2)))/{speed:.3f}))"
        return f"setpts='{expr}',", d / speed
    if abs(speed - 1.0) > 0.01:
        return f"setpts=PTS/{speed:.3f},", d / speed
    return "", d


def _build_motion_filter(motion_effect: str, intensity: float, target_w: int, target_h: int, clip_dur: float) -> str:
    mode = (motion_effect or "none").strip().lower()
    amt = max(0.0, min(1.0, float(intensity)))
    if mode == "none" or amt <= 0.01:
        return ""
    over_w = ((int(round(target_w * (1.0 + 0.22 * amt)))) // 2) * 2
    over_h = ((int(round(target_h * (1.0 + 0.22 * amt)))) // 2) * 2
    d_sec = max(0.5, float(clip_dur))
    frames = max(15, int(round(d_sec * 30.0)))

    if mode == "pan_left":
        max_dx = max(2, over_w - target_w)
        return f",scale={over_w}:{over_h}:flags=lanczos,crop=w={target_w}:h={target_h}:x='{max_dx}*(1-min(1,t/{d_sec:.2f}))':y='(ih-oh)/2'"
    if mode == "pan_right":
        max_dx = max(2, over_w - target_w)
        return f",scale={over_w}:{over_h}:flags=lanczos,crop=w={target_w}:h={target_h}:x='{max_dx}*min(1,t/{d_sec:.2f})':y='(ih-oh)/2'"
    if mode == "ken_burns_in":
        z_delta = round(0.18 * amt, 4)
        return f",zoompan=z='1+{z_delta}*(in/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={target_w}x{target_h}:fps=30"
    if mode == "ken_burns_out":
        z_delta = round(0.18 * amt, 4)
        z_top = round(1.0 + z_delta, 4)
        return f",zoompan=z='{z_top}-{z_delta}*(in/{frames})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={target_w}x{target_h}:fps=30"
    if mode == "pulse_zoom":
        z_delta = round(0.10 * amt, 4)
        return f",zoompan=z='1+{z_delta}*abs(sin(in*0.10))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={target_w}x{target_h}:fps=30"
    return ""


def _build_color_and_blur_filters(
    color_preset: str,
    brightness: float,
    contrast: float,
    saturation: float,
    blur_mode: str,
    blur_strength: float,
) -> str:
    filters: List[str] = []
    cp = (color_preset or "none").strip().lower()
    if cp == "cinema_teal_orange":
        filters.append("colorbalance=rs=-0.08:gs=-0.02:bs=0.10:rm=0.12:gm=0.02:bm=-0.06:rh=0.10:gh=0.03:bh=-0.08,eq=contrast=1.12:saturation=1.18")
    elif cp == "noir_monochrome":
        filters.append("hue=s=0,eq=contrast=1.35:brightness=-0.04,vignette=PI/4.5")
    elif cp == "warm_kodak_film":
        filters.append("colorbalance=rs=0.08:gs=0.03:bs=-0.06:rm=0.09:gm=0.04:bm=-0.04,eq=contrast=1.08:saturation=1.12:gamma=1.05")
    elif cp == "nordic_cool_slate":
        filters.append("colorbalance=rs=-0.08:gs=0.02:bs=0.12:rm=-0.05:gm=0.03:bm=0.09,eq=contrast=1.08:saturation=0.86")
    elif cp == "vivid_commercial":
        filters.append("eq=contrast=1.16:saturation=1.38:brightness=0.03")
    elif cp == "vintage_matte":
        filters.append("colorbalance=rs=0.05:gs=0.04:bs=-0.03,eq=contrast=0.92:saturation=0.84:brightness=0.04")

    br = max(-0.5, min(0.5, float(brightness)))
    ct = max(0.3, min(2.0, float(contrast)))
    sat = max(0.0, min(2.5, float(saturation)))
    if abs(br) > 0.01 or abs(ct - 1.0) > 0.01 or abs(sat - 1.0) > 0.01:
        filters.append(f"eq=brightness={br:.3f}:contrast={ct:.3f}:saturation={sat:.3f}")

    bm = (blur_mode or "none").strip().lower()
    bs = max(0.0, min(20.0, float(blur_strength)))
    eff_b = bs if bs > 0.2 else (4.0 if bm in ("gaussian", "box") else 0.0)
    if bm == "gaussian" and eff_b > 0.2:
        filters.append(f"gblur=sigma={eff_b:.2f}")
    elif bm == "box" and eff_b > 0.2:
        rad = max(1, int(round(eff_b)))
        filters.append(f"boxblur={rad}:1")
    elif bm == "vignette_soft":
        filters.append("vignette=PI/3.8")

    return ("," + ",".join(filters)) if filters else ""


async def compose_video_timeline(
    clips: List[Dict[str, Any]],
    output_path: str,
    aspect_ratio: str = "9:16",
    overlay_text: Optional[str] = None,
    overlay_image_path: Optional[str] = None,
    audio_path: Optional[str] = None,
    audio_volume: float = 0.85,
    transition_sec: float = 0.0,
    transition_style: str = "fade",
    reframe_mode: str = "fit",
    subtitle_srt: Optional[str] = None,
    caption_preset: str = "viral_karaoke",
    brand_dna: Optional[Dict[str, Any]] = None,
    speed_ramp: str = "constant",
    motion_effect: str = "none",
    motion_intensity: float = 0.6,
    blur_mode: str = "none",
    blur_strength: float = 0.0,
    color_preset: str = "none",
    brightness: float = 0.0,
    contrast: float = 1.0,
    saturation: float = 1.0,
    text_animation: str = "static_bottom",
    video_codec: Optional[str] = None,
    audio_codec: Optional[str] = None,
    quality_preset: Optional[str] = None,
    cancel_event: Optional[asyncio.Event] = None,
) -> Dict[str, Any]:
    """
    Sequence and trim one or more source clips, reframe to target aspect ratio,
    apply speed ramping, motion effects, color LUT grading, blur, xfade transitions,
    animated text/image overlays & kinetic captions, and export a verified media asset.
    """
    _ = cancel_event
    if not clips:
        raise ValueError("At least one video clip is required.")
    if len(clips) > 20:
        raise ValueError("Timeline composition limit exceeded (max 20 clips per compose).")
    if aspect_ratio not in ASPECT_EXPORT_DIMS:
        raise ValueError(f"Unsupported aspect_ratio '{aspect_ratio}'. Choose from {list(ASPECT_EXPORT_DIMS)}.")

    hw = get_hardware_profile()
    eff_quality = (quality_preset or hw["default_quality_preset"] or "balanced").strip().lower()
    raw_w, raw_h = ASPECT_EXPORT_DIMS[aspect_ratio]
    if eff_quality == "preview":
        target_w = max(360, ((int(round(raw_w * 0.67))) // 2) * 2)
        target_h = max(360, ((int(round(raw_h * 0.67))) // 2) * 2)
    else:
        target_w, target_h = raw_w, raw_h
    ffmpeg_bin = get_ffmpeg_binary()
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    profile = resolve_codec_profile(
        output_path=output_path,
        video_codec=video_codec,
        audio_codec=audio_codec,
        preset="faster",
        crf=24,
        audio_bitrate="128k",
        quality_preset=eff_quality,
    )

    with tempfile.TemporaryDirectory(prefix="ce_vcomp_") as tmp_dir:
        cmd: List[str] = [ffmpeg_bin, "-y"]
        clip_durations: List[float] = []
        filter_parts: List[str] = []

        active_reframe = reframe_mode in ("active", "active_opencv", "smart")
        if active_reframe:
            from engines.reframing.active_tracker import (
                _build_piecewise_axis_expr,
                _compute_crop_box,
                analyze_subject_trajectory,
            )

        for idx, clip in enumerate(clips):
            src = str(clip["path"])
            if not os.path.isfile(src):
                raise FileNotFoundError(f"Timeline clip not found: {src}")
            start_s = max(0.0, float(clip.get("start_sec") or 0.0))
            end_s = clip.get("end_sec")
            speed = max(0.5, min(2.0, float(clip.get("speed") or 1.0)))
            if start_s > 0:
                cmd.extend(["-ss", f"{start_s:.3f}"])
            if end_s is not None and float(end_s) > start_s:
                cmd.extend(["-to", f"{float(end_s):.3f}"])
                raw_dur = float(end_s) - start_s
            else:
                probe = await probe_media_file(src)
                dur = float(probe.get("format", {}).get("duration") or 3.0)
                raw_dur = max(0.5, dur - start_s)

            pts_filter, est_dur = _build_pts_filter(speed, speed_ramp, raw_dur)
            clip_durations.append(max(0.25, est_dur))
            cmd.extend(["-i", src])

            reframe_chain = ""
            if active_reframe:
                traj = await asyncio.to_thread(analyze_subject_trajectory, src, sample_fps=2.0, max_samples=120)
                sw, sh = int(traj["width"]), int(traj["height"])
                cw, ch, _, _ = _compute_crop_box(sw, sh, aspect_ratio)
                max_x, max_y = max(0, sw - cw), max(0, sh - ch)
                if cw < sw or ch < sh:
                    window_samples = [
                        s for s in traj["samples"]
                        if s["t"] >= max(0.0, start_s - 0.5) and (end_s is None or s["t"] <= float(end_s) + 0.5)
                    ] or traj["samples"]
                    x_pts = [
                        (
                            max(0.0, (float(s["t"]) - start_s) / speed),
                            int(s["shot_idx"]),
                            max(0, min(max_x, int(round(float(s["fx"]) * sw - cw * 0.5)))),
                        )
                        for s in window_samples
                    ]
                    y_pts = [
                        (
                            max(0.0, (float(s["t"]) - start_s) / speed),
                            int(s["shot_idx"]),
                            max(0, min(max_y, int(round(float(s["fy"]) * sh - ch * 0.5)))),
                        )
                        for s in window_samples
                    ]
                    ex = _build_piecewise_axis_expr(x_pts, clip_durations[-1], max_x)
                    ey = _build_piecewise_axis_expr(y_pts, clip_durations[-1], max_y)
                    reframe_chain = f"crop=w={cw}:h={ch}:x='{ex}':y='{ey}',scale={target_w}:{target_h}:flags=lanczos,"

            motion_chain = _build_motion_filter(motion_effect, motion_intensity, target_w, target_h, clip_durations[-1])

            if reframe_chain:
                filter_parts.append(
                    f"[{idx}:v]{pts_filter}{reframe_chain}fps=30{motion_chain},setsar=1,format=yuv420p[v{idx}]"
                )
            else:
                filter_parts.append(
                    f"[{idx}:v]{pts_filter}fps=30,scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
                    f"crop={target_w}:{target_h}{motion_chain},setsar=1,format=yuv420p[v{idx}]"
                )

        valid_xfade = transition_style if transition_style in VALID_XFADE_IDS else "fade"
        if len(clips) == 1:
            video_label = "[v0]"
        elif transition_sec > 0.05 and all(d > transition_sec + 0.2 for d in clip_durations):
            prev_label = "[v0]"
            offset_acc = clip_durations[0] - transition_sec
            for idx in range(1, len(clips)):
                out_lbl = f"[vx{idx}]"
                filter_parts.append(
                    f"{prev_label}[v{idx}]xfade=transition={valid_xfade}:duration={transition_sec:.2f}:offset={max(0.1, offset_acc):.2f}{out_lbl}"
                )
                prev_label = out_lbl
                offset_acc += clip_durations[idx] - transition_sec
            video_label = prev_label
        else:
            joined = "".join(f"[v{i}]" for i in range(len(clips)))
            filter_parts.append(f"{joined}concat=n={len(clips)}:v=1:a=0[vcat]")
            video_label = "[vcat]"

        post_chain = _build_color_and_blur_filters(
            color_preset=color_preset,
            brightness=brightness,
            contrast=contrast,
            saturation=saturation,
            blur_mode=blur_mode,
            blur_strength=blur_strength,
        )
        if post_chain:
            filter_parts.append(f"{video_label}{post_chain.lstrip(',')}[vfx]")
            video_label = "[vfx]"

        next_input_idx = len(clips)

        if overlay_image_path and os.path.isfile(overlay_image_path):
            cmd.extend(["-i", overlay_image_path])
            ov_idx = next_input_idx
            next_input_idx += 1
            filter_parts.append(f"[{ov_idx}:v]scale=160:-1[ovimg]")
            filter_parts.append(f"{video_label}[ovimg]overlay=36:36[vovimg]")
            video_label = "[vovimg]"

        if overlay_text and overlay_text.strip():
            badge_png = os.path.join(tmp_dir, "badge.png")
            await asyncio.to_thread(_render_text_badge_png, overlay_text, target_w, badge_png)
            cmd.extend(["-loop", "1", "-t", "600", "-i", badge_png])
            txt_idx = next_input_idx
            next_input_idx += 1
            ta = (text_animation or "static_bottom").strip().lower()
            ov_src = f"[{txt_idx}:v]"
            if ta == "fade_scale_center":
                filter_parts.append(f"[{txt_idx}:v]format=rgba,fade=t=in:st=0.10:d=0.45:alpha=1[txtanim]")
                ov_src = "[txtanim]"
                ov_pos = "x='(W-w)/2':y='(H-h)/2'"
            elif ta == "slide_up_reveal":
                ov_pos = "x='(W-w)/2':y='if(lt(t,0.55), H-(h+56)*(t/0.55), H-h-56)'"
            elif ta == "slide_left_lower_third":
                ov_pos = "x='if(lt(t,0.55), -w+(36+w)*(t/0.55), 36)':y='H-h-64'"
            elif ta == "kinetic_bounce":
                ov_pos = "x='(W-w)/2':y='if(lt(t,0.60), (H-h-56) + 28*cos(t*12)*(1-t/0.60), H-h-56)'"
            else:
                ov_pos = "x=(W-w)/2:y=H-h-56"
            filter_parts.append(f"{video_label}{ov_src}overlay={ov_pos}:shortest=1[vovtxt]")
            video_label = "[vovtxt]"

        subtitles_burned = False
        if subtitle_srt and subtitle_srt.strip():
            from engines.captions.ass_generator import (
                escape_ffmpeg_filter_path,
                parse_srt_to_segments,
                segments_to_ass,
            )

            segs = parse_srt_to_segments(subtitle_srt)
            if segs:
                ass_content = segments_to_ass(
                    segs,
                    width=target_w,
                    height=target_h,
                    preset=caption_preset,
                    brand_dna=brand_dna,
                )
                ass_path = os.path.join(tmp_dir, "captions.ass")
                with open(ass_path, "w", encoding="utf-8") as fh_ass:
                    fh_ass.write(ass_content)
                escaped_ass = escape_ffmpeg_filter_path(ass_path)
                filter_parts.append(f"{video_label}ass=filename='{escaped_ass}'[vsub]")
                video_label = "[vsub]"
                subtitles_burned = True

        map_args = ["-map", video_label]
        has_audio_track = bool(audio_path and os.path.isfile(audio_path))
        if has_audio_track:
            cmd.extend(["-i", audio_path])
            aud_idx = next_input_idx
            vol = max(0.0, min(3.0, float(audio_volume)))
            filter_parts.append(f"[{aud_idx}:a]volume={vol:.2f}[aout]")
            map_args.extend(["-map", "[aout]", "-shortest"])
        else:
            map_args.append("-an")

        filter_graph = ";".join(filter_parts)
        if len(filter_graph) < 4096:
            cmd.extend(["-filter_complex", filter_graph, *map_args, *profile.output_args, output_path])
        else:
            script_path = os.path.join(tmp_dir, "compose.ffscript")
            with open(script_path, "w", encoding="utf-8") as fh_sc:
                fh_sc.write(filter_graph)
            cmd.extend(["-/filter_complex", script_path, *map_args, *profile.output_args, output_path])
        await run_async_command(cmd, timeout_seconds=300.0)

    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError(f"Composed video output missing or empty: {output_path}")

    out_probe = await probe_media_file(output_path)
    out_fmt = out_probe.get("format", {})
    return {
        "file_path": output_path,
        "file_size_bytes": int(out_fmt.get("size", os.path.getsize(output_path))),
        "duration_seconds": float(out_fmt.get("duration", 0.0)),
        "aspect_ratio": aspect_ratio,
        "width": target_w,
        "height": target_h,
        "clip_count": len(clips),
        "has_audio": has_audio_track,
        "subtitles_burned": subtitles_burned,
        "transition_applied": valid_xfade,
        "speed_ramp": speed_ramp,
        "motion_effect": motion_effect,
        "blur_mode": blur_mode,
        "color_preset": color_preset,
        "text_animation": text_animation,
        "container": profile.container,
        "video_codec": profile.video_codec,
    }
