import re
import os
from typing import List, Dict, Any
from engines.rendering.utils.ffmpeg_base import run_ffmpeg

async def detect_silence_intervals(
    video_or_audio_path: str,
    noise_db: float = -30.0,
    min_silence_duration: float = 0.35,
    timeout: int = 120
) -> List[Dict[str, float]]:
    """
    Detects natural silence intervals in an audio/video stream using FFmpeg's silencedetect filter.
    Returns a list of intervals: [{"start": 1.2, "end": 1.7, "duration": 0.5}, ...]
    """
    if not os.path.isfile(video_or_audio_path):
        raise FileNotFoundError(f"File not found: {video_or_audio_path}")

    args = [
        "-y",
        "-i", video_or_audio_path,
        "-af", f"silencedetect=noise={noise_db}dB:d={min_silence_duration}",
        "-f", "null",
        "-"
    ]

    result = await run_ffmpeg(args, timeout=timeout)
    stderr = result.stderr or ""

    intervals: List[Dict[str, float]] = []
    current_start = None

    for line in stderr.splitlines():
        # [silencedetect @ ...] silence_start: 3.421
        start_match = re.search(r"silence_start:\s*([0-9.]+)", line)
        if start_match:
            current_start = float(start_match.group(1))

        # [silencedetect @ ...] silence_end: 4.102 | silence_duration: 0.681
        end_match = re.search(r"silence_end:\s*([0-9.]+)", line)
        if end_match and current_start is not None:
            end_val = float(end_match.group(1))
            intervals.append({
                "start": round(current_start, 3),
                "end": round(end_val, 3),
                "duration": round(end_val - current_start, 3)
            })
            current_start = None

    return intervals

def find_nearest_silence(
    timestamp: float,
    silences: List[Dict[str, float]],
    window: float = 2.0
) -> float:
    """
    Snaps a target timestamp to the nearest silence midpoint within `window` seconds.
    If no silence is found within the window, returns the original timestamp.
    """
    if not silences:
        return timestamp

    best_point = timestamp
    min_dist = float("inf")

    for s in silences:
        midpoint = (s["start"] + s["end"]) / 2.0
        dist = abs(midpoint - timestamp)
        if dist <= window and dist < min_dist:
            min_dist = dist
            best_point = midpoint

    return round(best_point, 3)
