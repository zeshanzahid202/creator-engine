"""
Creator Engine — Multi-Clip Video Timeline & Overlay Composer (`engines.rendering.video_composer`)
Supports ordered clip sequencing, clip trimming, crossfade/concat transitions, aspect ratio
presets (16:9, 9:16, 1:1, 4:5), image/text badge overlays via RGBA compositing, and codec-policy
compliant export (WebM/MP4) using centralized `get_ffmpeg_binary()` & `resolve_codec_profile()`.
"""

from __future__ import annotations

import os
import tempfile
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from engines.rendering.probe.prober import probe_media_file
from engines.rendering.utils.ffmpeg_base import (
    get_ffmpeg_binary,
    resolve_codec_profile,
    run_async_command,
)

ASPECT_EXPORT_DIMS: Dict[str, Tuple[int, int]] = {
    "16:9": (1280, 720),
    "9:16": (720, 1280),
    "1:1": (720, 720),
    "4:5": (720, 900),
}


def _render_text_badge_png(text: str, target_w: int, out_png: str) -> str:
    """Create a transparent RGBA banner PNG with OpenCV for crisp FFmpeg overlay without fontconfig."""
    w = max(320, min(target_w - 64, 960))
    h = 92
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    # Dark translucent badge pill
    rgba[:, :, 0] = 16
    rgba[:, :, 1] = 17
    rgba[:, :, 2] = 24
    rgba[:, :, 3] = 215
    # Top accent stripe (Electric Cobalt)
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
    video_codec: Optional[str] = None,
    audio_codec: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Sequence and trim one or more source clips, reframe to target aspect ratio,
    composite optional text/image overlays, and export a verified media asset.
    """
    if not clips:
        raise ValueError("At least one video clip is required.")
    if aspect_ratio not in ASPECT_EXPORT_DIMS:
        raise ValueError(f"Unsupported aspect_ratio '{aspect_ratio}'. Choose from {list(ASPECT_EXPORT_DIMS)}.")

    target_w, target_h = ASPECT_EXPORT_DIMS[aspect_ratio]
    ffmpeg_bin = get_ffmpeg_binary()
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    profile = resolve_codec_profile(
        output_path=output_path,
        video_codec=video_codec,
        audio_codec=audio_codec,
        preset="faster",
        crf=24,
        audio_bitrate="128k",
    )

    with tempfile.TemporaryDirectory(prefix="ce_vcomp_") as tmp_dir:
        cmd: List[str] = [ffmpeg_bin, "-y"]
        clip_durations: List[float] = []
        filter_parts: List[str] = []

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
            clip_durations.append(max(0.2, raw_dur / speed))
            cmd.extend(["-i", src])
            pts_filter = f"setpts=PTS/{speed:.3f}," if abs(speed - 1.0) > 0.01 else ""
            filter_parts.append(
                f"[{idx}:v]{pts_filter}fps=30,scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
                f"crop={target_w}:{target_h},setsar=1,format=yuv420p[v{idx}]"
            )

        valid_xfade = transition_style if transition_style in ("fade", "wipeleft", "wiperight", "wipeup", "slideleft", "slideright", "circleopen", "dissolve", "radial") else "fade"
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
            _render_text_badge_png(overlay_text, target_w, badge_png)
            cmd.extend(["-i", badge_png])
            txt_idx = next_input_idx
            next_input_idx += 1
            filter_parts.append(f"{video_label}[{txt_idx}:v]overlay=(W-w)/2:H-h-56[vout]")
            video_label = "[vout]"
        else:
            filter_parts.append(f"{video_label}null[vout]")
            video_label = "[vout]"

        has_audio_track = bool(audio_path and os.path.isfile(audio_path))
        map_args: List[str] = ["-map", video_label]
        if has_audio_track:
            cmd.extend(["-i", audio_path])  # type: ignore[arg-type]
            aud_idx = next_input_idx
            vol = max(0.0, min(3.0, float(audio_volume)))
            filter_parts.append(f"[{aud_idx}:a]volume={vol:.2f}[aout]")
            map_args.extend(["-map", "[aout]", "-shortest"])
        else:
            map_args.append("-an")

        cmd.extend(["-filter_complex", ";".join(filter_parts), *map_args, *profile.output_args, output_path])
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
        "container": profile.container,
        "video_codec": profile.video_codec,
    }
