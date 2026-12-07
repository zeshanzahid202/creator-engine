"""
UniEraX Creator Engine — Media Prober Service
Invokes ffprobe to extract raw container, stream, and format details in JSON.
"""

import os
import json
import logging
from typing import Dict, Any
from engines.rendering.utils.ffmpeg_base import get_ffprobe_binary, run_async_command, FFmpegExecutionError

logger = logging.getLogger("unierax.prober")

async def probe_media_file(file_path: str, timeout_seconds: float = 30.0) -> Dict[str, Any]:
    """
    Run ffprobe against the given file and return the parsed JSON object.
    Raises FileNotFoundError, ValueError, or FFmpegExecutionError.
    """
    if not os.path.isfile(file_path):
        raise FileNotFoundError(f"Media file not found: {file_path}")

    if os.path.getsize(file_path) == 0:
        raise ValueError(f"Media file is empty (0 bytes): {file_path}")

    ffprobe_bin = get_ffprobe_binary()
    cmd = [
        ffprobe_bin,
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        "-show_error",
        file_path
    ]

    try:
        returncode, stdout, stderr = await run_async_command(cmd, timeout_seconds=timeout_seconds)
    except FFmpegExecutionError as e:
        logger.error("ffprobe failed for %s: %s", file_path, e.stderr)
        raise ValueError(f"Corrupted or unrecognized media container: {file_path}")

    try:
        data = json.loads(stdout)
    except json.JSONDecodeError as e:
        logger.error("Failed to parse ffprobe JSON output: %s", stdout[:200])
        raise ValueError("Invalid ffprobe response output")

    if "error" in data:
        err_msg = data["error"].get("string", "Unknown stream error")
        raise ValueError(f"ffprobe detected media error: {err_msg}")

    return data
