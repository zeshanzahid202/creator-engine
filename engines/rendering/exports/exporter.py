"""
UniEraX Creator Engine — Final MP4 Video Export Service
Renders production-ready, broad-compatibility H.264/AAC MP4 files with metadata verification.
"""

import os
import logging
from typing import Optional, Callable, Dict, Any
from engines.rendering.utils.ffmpeg_base import get_ffmpeg_binary, resolve_codec_profile, run_async_command
from engines.rendering.probe.prober import probe_media_file

logger = logging.getLogger("unierax.exporter")

QUALITY_PRESETS: Dict[str, Dict[str, Any]] = {
    "draft": {"crf": 26, "preset": "faster", "audio_bitrate": "128k"},
    "standard": {"crf": 21, "preset": "medium", "audio_bitrate": "192k"},
    "high": {"crf": 18, "preset": "slow", "audio_bitrate": "256k"}
}

RESOLUTION_MAX_DIMENSIONS: Dict[str, int] = {
    "720p": 1280,
    "1080p": 1920,
    "4k": 3840
}

async def render_final_export(
    input_path: str,
    output_path: str,
    resolution: str = "1080p",
    quality: str = "standard",
    target_fps: Optional[int] = None,
    video_codec: Optional[str] = None,
    audio_codec: Optional[str] = None,
    progress_callback: Optional[Callable[[Dict[str, Any]], None]] = None,
    timeout_seconds: float = 1800.0 # 30 mins max
) -> Dict[str, Any]:
    """
    Render production export using configurable runtime codecs (MP4 H.264/AAC or royalty-free WebM VP9/Opus).
    Returns dictionary with file_path, file_size_bytes, duration, and render metrics.
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input media not found: {input_path}")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    ffmpeg_bin = get_ffmpeg_binary()

    q_config = QUALITY_PRESETS.get(quality, QUALITY_PRESETS["standard"])
    crf = q_config["crf"]
    preset = q_config["preset"]
    audio_bitrate = q_config["audio_bitrate"]

    profile = resolve_codec_profile(
        output_path=output_path,
        video_codec=video_codec,
        audio_codec=audio_codec,
        preset=preset,
        crf=crf,
        audio_bitrate=audio_bitrate,
    )

    max_dim = RESOLUTION_MAX_DIMENSIONS.get(resolution, 1920)

    # Scale filter ensuring width & height are divisible by 2 and don't exceed max dimension
    vf_filters = [
        f"scale='if(gt(iw,ih),min(iw,{max_dim}),-2)':'if(gt(iw,ih),-2,min(ih,{max_dim}))'"
    ]

    if target_fps:
        vf_filters.append(f"fps={target_fps}")

    vf_str = ",".join(vf_filters)

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i", input_path,
        "-vf", vf_str,
        *profile.output_args,
        "-progress", "pipe:1",
        output_path
    ]

    logger.info(
        "Rendering export (%s, %s, %s/%s): %s -> %s",
        resolution,
        quality,
        profile.video_codec,
        profile.audio_codec,
        input_path,
        output_path,
    )
    await run_async_command(cmd, timeout_seconds=timeout_seconds, progress_callback=progress_callback)

    if not os.path.isfile(output_path) or os.path.getsize(output_path) == 0:
        raise RuntimeError(f"Export rendering failed: empty or missing output {output_path}")

    # Validate output container integrity via probe
    out_probe = await probe_media_file(output_path)
    out_fmt = out_probe.get("format", {})
    file_size = int(out_fmt.get("size", os.path.getsize(output_path)))
    duration = float(out_fmt.get("duration", 0.0))

    return {
        "file_path": output_path,
        "file_size_bytes": file_size,
        "duration_seconds": duration,
        "resolution": resolution,
        "quality": quality,
        "container": profile.container,
        "video_codec": profile.video_codec,
        "audio_codec": profile.audio_codec,
    }
