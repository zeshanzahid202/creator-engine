import os
import re
import asyncio
import logging
from typing import List, Dict, Any
from engines.rendering.utils.ffmpeg_base import run_ffmpeg

logger = logging.getLogger("unierax.scene_analysis")

async def detect_scenes_pyscenedetect(video_path: str, threshold: float = 27.0) -> List[Dict[str, Any]]:
    """
    Detects scene boundaries using PySceneDetect ContentDetector in an async threadpool.
    """
    loop = asyncio.get_running_loop()

    def _sync_detect():
        from scenedetect import open_video, SceneManager, ContentDetector
        video = open_video(video_path)
        scene_manager = SceneManager()
        scene_manager.add_detector(ContentDetector(threshold=threshold))
        scene_manager.detect_scenes(video)
        scene_list = scene_manager.get_scene_list()

        scenes = []
        for idx, (start_time, end_time) in enumerate(scene_list):
            scenes.append({
                "scene_index": idx,
                "start_time": round(start_time.get_seconds(), 3),
                "end_time": round(end_time.get_seconds(), 3),
                "start_frame": start_time.get_frames(),
                "end_frame": end_time.get_frames(),
                "cut_type": "cut"
            })
        return scenes

    return await loop.run_in_executor(None, _sync_detect)

async def detect_scenes_ffmpeg(video_path: str, threshold: float = 0.35, timeout: int = 120) -> List[Dict[str, Any]]:
    """
    Fallback scene detection using FFmpeg scene filter: select='gt(scene,0.35)'
    Fast and zero-dependency.
    """
    args = [
        "-y",
        "-i", video_path,
        "-filter_complex", f"select='gt(scene,{threshold})',metadata=print:file=-",
        "-f", "null",
        "-"
    ]

    result = await run_ffmpeg(args, timeout=timeout)
    stdout = result.stdout or ""
    stderr = result.stderr or ""

    cut_timestamps = [0.0]
    for line in (stdout + "\n" + stderr).splitlines():
        # pts_time: 4.521
        m = re.search(r"pts_time:\s*([0-9.]+)", line)
        if m:
            t = float(m.group(1))
            if t > cut_timestamps[-1] + 1.0: # Minimum 1s scene
                cut_timestamps.append(round(t, 3))

    scenes = []
    for i in range(len(cut_timestamps)):
        start = cut_timestamps[i]
        end = cut_timestamps[i + 1] if i + 1 < len(cut_timestamps) else start + 10.0
        scenes.append({
            "scene_index": i,
            "start_time": start,
            "end_time": end,
            "start_frame": int(start * 30),
            "end_frame": int(end * 30),
            "cut_type": "cut"
        })
    return scenes

async def detect_scenes(video_path: str, max_duration: float = 86400.0) -> List[Dict[str, Any]]:
    """
    Orchestrated scene detection: tries PySceneDetect first, falls back to FFmpeg scene filter.
    """
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"Video file not found: {video_path}")

    try:
        scenes = await detect_scenes_pyscenedetect(video_path)
        if scenes:
            return scenes
    except Exception as e:
        logger.warning(f"PySceneDetect encountered error ({e}), using FFmpeg scene filter.")

    try:
        return await detect_scenes_ffmpeg(video_path)
    except Exception as e:
        logger.error(f"FFmpeg scene detector also failed ({e}). Returning single baseline scene.")
        return [{
            "scene_index": 0,
            "start_time": 0.0,
            "end_time": round(max_duration, 3),
            "start_frame": 0,
            "end_frame": int(max_duration * 30),
            "cut_type": "baseline"
        }]
