"""
UniEraX Creator Engine — Thumbnail Generation Service
Extracts high-resolution JPG posters, timestamp-targeted frames, and scrub previews.
"""

import os
import logging
from typing import List, Dict, Any, Optional
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, run_async_command, FFmpegExecutionError

logger = logging.getLogger("unierax.thumbnails")

async def extract_thumbnail(
    input_path: str,
    output_path: str,
    timestamp_seconds: float = 1.0,
    width: Optional[int] = 640,
    quality: int = 2,
    timeout_seconds: float = 30.0
) -> str:
    """
    Extract a single frame thumbnail at the specified timestamp.
    Uses fast input-seeking (-ss before -i) for sub-second extraction.
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input video not found: {input_path}")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()

    # Scale filter if width specified (preserves aspect ratio: scale=w:-1 or scale=w:-2 for even dims)
    vf_filter = f"scale={width}:-2" if width else "null"

    cmd = [
        ffmpeg_bin,
        "-y",
        "-ss", str(max(0.0, timestamp_seconds)),
        "-i", input_path,
        "-vframes", "1",
        "-vf", vf_filter,
        "-q:v", str(quality),
        output_path
    ]

    try:
        await run_async_command(cmd, timeout_seconds=timeout_seconds)
    except FFmpegExecutionError as e:
        logger.warning("Fast seek failed for %s, trying accurate decode seek: %s", input_path, e.stderr[-200:])
        # Fallback to accurate seek (-ss after -i)
        fallback_cmd = [
            ffmpeg_bin,
            "-y",
            "-i", input_path,
            "-ss", str(max(0.0, timestamp_seconds)),
            "-vframes", "1",
            "-vf", vf_filter,
            "-q:v", str(quality),
            output_path
        ]
        await run_async_command(fallback_cmd, timeout_seconds=timeout_seconds)

    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError(f"Thumbnail generation produced empty output: {output_path}")

    logger.info("Generated thumbnail at %s -> %s", timestamp_seconds, output_path)
    return output_path


async def generate_preview_sprites(
    input_path: str,
    output_dir: str,
    duration_seconds: float,
    num_frames: int = 5,
    width: int = 320
) -> List[Dict[str, Any]]:
    """
    Extract multiple preview frames across the video for hover scrubbing.
    Returns list of dicts with timestamp, relative path, and filename.
    """
    os.makedirs(output_dir, exist_ok=True)
    frames = []

    if duration_seconds <= 0:
        duration_seconds = 1.0

    step = duration_seconds / (num_frames + 1)
    for i in range(1, num_frames + 1):
        ts = round(step * i, 2)
        frame_filename = f"scrub_{i:02d}_{int(ts)}s.jpg"
        out_path = os.path.join(output_dir, frame_filename)
        try:
            await extract_thumbnail(
                input_path=input_path,
                output_path=out_path,
                timestamp_seconds=ts,
                width=width
            )
            frames.append({
                "timestamp": ts,
                "file_name": frame_filename,
                "file_path": out_path
            })
        except Exception as e:
            logger.warning("Failed to extract scrub frame at %ss: %s", ts, e)

    return frames
