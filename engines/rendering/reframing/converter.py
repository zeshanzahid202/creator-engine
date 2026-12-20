"""
UniEraX Creator Engine — Aspect Ratio Converter & Reframing Service
Transforms video aspect ratios (9:16, 16:9, 1:1, 4:5) using Fit (pad) and Fill (crop) modes.
"""

import os
import logging
from typing import Optional, Callable, Dict, Any, Tuple
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, resolve_codec_profile, run_async_command

logger = logging.getLogger("unierax.reframing")

TARGET_DIMENSIONS: Dict[str, Tuple[int, int]] = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350)
}

def build_reframe_filter(
    target_aspect: str,
    mode: str = "fit",
    bg_color: str = "black",
    crop_x_percent: float = 50.0,
    crop_y_percent: float = 50.0
) -> str:
    """
    Build the FFmpeg complex video filter string for aspect ratio conversion.
    
    Modes:
    - 'fit': Scale to fit inside target box, then pad with background color (letterbox / pillarbox).
             Preserves 100% of the image without any cropping.
    - 'fill' / 'crop': Scale to fill the target box entirely, then crop to target dimensions.
             Centered by default (crop_x_percent=50), or aligned according to user setting.
    """
    if target_aspect not in TARGET_DIMENSIONS:
        raise ValueError(f"Unsupported aspect ratio: {target_aspect}. Supported: {list(TARGET_DIMENSIONS.keys())}")

    target_w, target_h = TARGET_DIMENSIONS[target_aspect]

    if mode == "fit":
        # Scale to fit inside target_w x target_h, then pad to target_w:target_h centered
        # scale='min(target_w, iw*target_h/ih)':-2:force_original_aspect_ratio=decrease
        return (
            f"scale={target_w}:{target_h}:force_original_aspect_ratio=decrease,"
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:color={bg_color}"
        )
    elif mode in ("fill", "crop"):
        # Scale to fill target dimensions completely, then crop
        # scale='max(target_w, iw*target_h/ih)':-2:force_original_aspect_ratio=increase
        # crop=target_w:target_h:x:y
        x_calc = f"(iw-{target_w})*{crop_x_percent / 100.0}"
        y_calc = f"(ih-{target_h})*{crop_y_percent / 100.0}"
        return (
            f"scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
            f"crop={target_w}:{target_h}:{x_calc}:{y_calc}"
        )
    else:
        raise ValueError(f"Unknown reframe mode '{mode}'. Choose 'fit' or 'crop'.")


async def convert_aspect_ratio(
    input_path: str,
    output_path: str,
    target_aspect: str = "9:16",
    mode: str = "fit",
    bg_color: str = "black",
    crf: int = 21,
    preset: str = "medium",
    video_codec: Optional[str] = None,
    audio_codec: Optional[str] = None,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
    timeout_seconds: float = 900.0
) -> str:
    """
    Convert video to target aspect ratio (9:16, 16:9, 1:1, 4:5).
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input video not found: {input_path}")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()

    if mode in ("active", "active_opencv", "smart"):
        from engines.reframing.active_tracker import convert_active_reframe

        await convert_active_reframe(
            input_path=input_path,
            output_path=output_path,
            target_aspect=target_aspect,
            progress_callback=progress_callback,
        )
        if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
            raise RuntimeError(f"Active reframing failed or produced empty file: {output_path}")
        return output_path

    vf_filter = build_reframe_filter(target_aspect, mode=mode, bg_color=bg_color)
    profile = resolve_codec_profile(
        output_path=output_path,
        video_codec=video_codec,
        audio_codec=audio_codec,
        preset=preset,
        crf=crf,
        audio_bitrate="192k",
    )

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", input_path,
        "-vf", vf_filter,
        *profile.output_args,
        "-progress", "pipe:1",
        output_path
    ]

    logger.info("Converting aspect ratio %s [%s, mode=%s] -> %s", input_path, target_aspect, mode, output_path)
    await run_async_command(cmd, timeout_seconds=timeout_seconds, progress_callback=progress_callback)

    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError(f"Aspect ratio conversion failed or produced empty file: {output_path}")

    return output_path
