from typing import List, Dict, Any
from engines.audio_analysis.silence_detection.detector import find_nearest_silence

def refine_clip_boundaries(
    start_time: float,
    end_time: float,
    silences: List[Dict[str, float]],
    scenes: List[Dict[str, Any]],
    min_duration: float = 15.0,
    max_duration: float = 60.0,
    media_duration: float = 86400.0
) -> Dict[str, float]:
    """
    Snaps clip boundaries to speech pauses / silence intervals and visual scene cuts.
    Prevents abrupt mid-word speech clipping and awkward visual jumps.
    """
    # 1. Snap start time to nearest preceding or surrounding silence
    refined_start = find_nearest_silence(start_time, silences, window=1.5)

    # 2. Snap end time to nearest silence
    refined_end = find_nearest_silence(end_time, silences, window=2.0)

    # 3. Consider nearby scene cuts
    for scene in scenes:
        cut_t = scene.get("start_time", 0.0)
        # If a scene cut happens right around start (+/- 0.8s), align to it
        if abs(cut_t - refined_start) <= 0.8:
            refined_start = cut_t
            break

    # 4. Enforce duration bounds
    dur = refined_end - refined_start
    if dur < min_duration:
        refined_end = min(media_duration, refined_start + min_duration)
    elif dur > max_duration:
        refined_end = refined_start + max_duration

    # 5. Clamp to media boundaries
    refined_start = max(0.0, round(refined_start, 3))
    refined_end = min(media_duration, round(refined_end, 3))

    return {
        "start_time": refined_start,
        "end_time": refined_end,
        "duration": round(refined_end - refined_start, 3)
    }
