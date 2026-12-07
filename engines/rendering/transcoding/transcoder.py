"""
UniEraX Creator Engine — Video Transcoding & Playback Proxy Service
Compiles high-efficiency, faststart H.264/AAC proxies for immediate browser playback.
"""

import os
import logging
from typing import Optional, Callable, Dict, Any
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, resolve_codec_profile, run_async_command

logger = logging.getLogger("unierax.transcoder")

async def generate_playback_proxy(
    input_path: str,
    output_path: str,
    max_height: int = 720,
    crf: int = 24,
    preset: str = "veryfast",
    video_codec: Optional[str] = None,
    audio_codec: Optional[str] = None,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
    timeout_seconds: float = 600.0
) -> str:
    r"""
    Transcode input video to browser-playable proxy using configured runtime codec profile.
    Scale down if height > max_height, keeping aspect ratio even (scale=-2:min(ih\,720)).
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Source video not found: {input_path}")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()

    # Scale to max height while keeping width even (-2)
    scale_filter = f"scale=-2:'min(ih,{max_height})'"
    profile = resolve_codec_profile(
        output_path=output_path,
        video_codec=video_codec,
        audio_codec=audio_codec,
        preset=preset,
        crf=crf,
        audio_bitrate="128k",
    )

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", input_path,
        "-vf", scale_filter,
        *profile.output_args,
        "-progress", "pipe:1",
        output_path
    ]

    logger.info("Generating playback proxy: %s -> %s", input_path, output_path)
    await run_async_command(cmd, timeout_seconds=timeout_seconds, progress_callback=progress_callback)

    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError(f"Proxy generation failed or output is empty: {output_path}")

    return output_path
