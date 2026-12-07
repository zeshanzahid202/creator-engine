"""
UniEraX Creator Engine — Video Trimming Service
Frame-accurate trimming and fast keyframe stream cutting.
"""

import os
import logging
from typing import Optional, Callable, Dict, Any
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, resolve_codec_profile, run_async_command

logger = logging.getLogger("unierax.trimmer")

async def trim_video(
    input_path: str,
    output_path: str,
    start_seconds: float,
    end_seconds: float,
    accurate: bool = True,
    crf: int = 20,
    preset: str = "medium",
    video_codec: Optional[str] = None,
    audio_codec: Optional[str] = None,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
    timeout_seconds: float = 600.0
) -> str:
    """
    Trim video range from start_seconds to end_seconds.
    
    Modes:
    - accurate=True (Default): Decodes and re-encodes at cut boundaries using configured runtime codecs.
      Guarantees exact frame-level accuracy, audio-sync, and smooth transitions.
    - accurate=False: Stream copy (-c copy). Fast, zero CPU overhead, but snaps to nearest keyframe.
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Source video not found: {input_path}")

    if start_seconds < 0:
        raise ValueError("start_seconds must be non-negative")

    if end_seconds <= start_seconds:
        raise ValueError(f"end_seconds ({end_seconds}) must be greater than start_seconds ({start_seconds})")

    duration = end_seconds - start_seconds
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()

    if accurate:
        profile = resolve_codec_profile(
            output_path=output_path,
            video_codec=video_codec,
            audio_codec=audio_codec,
            preset=preset,
            crf=crf,
            audio_bitrate="192k",
        )
        # Re-encode mode: input-seeking (-ss before -i) for speed + re-encode for frame accuracy
        cmd = [
            ffmpeg_bin,
            "-y",
            "-ss", str(start_seconds),
            "-i", input_path,
            "-t", str(duration),
            *profile.output_args,
            "-progress", "pipe:1",
            output_path
        ]
    else:
        container_ext = os.path.splitext(output_path)[1].lower().lstrip(".")
        stream_copy_flags = ["-movflags", "+faststart"] if container_ext in ("mp4", "m4v", "mov", "") else []
        # Stream copy mode
        cmd = [
            ffmpeg_bin,
            "-y",
            "-ss", str(start_seconds),
            "-to", str(end_seconds),
            "-i", input_path,
            "-c", "copy",
            *stream_copy_flags,
            "-progress", "pipe:1",
            output_path
        ]

    logger.info("Trimming video: %s [%ss to %ss] -> %s (accurate=%s)", input_path, start_seconds, end_seconds, output_path, accurate)
    await run_async_command(cmd, timeout_seconds=timeout_seconds, progress_callback=progress_callback)

    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError(f"Trimming failed or produced empty file: {output_path}")

    return output_path
