from typing import List, Dict, Any

def calculate_speech_density(segments: List[Dict[str, Any]], total_duration: float) -> Dict[str, Any]:
    """
    Computes speech activity metrics:
    - total_speech_seconds
    - speech_ratio (0.0 to 1.0)
    - words_per_minute (WPM)
    """
    if total_duration <= 0:
        return {"total_speech_seconds": 0.0, "speech_ratio": 0.0, "wpm": 0.0}

    total_speech = 0.0
    total_words = 0

    for s in segments:
        dur = max(0.0, s["end"] - s["start"])
        total_speech += dur
        words = s.get("text", "").split()
        total_words += len(words)

    speech_ratio = min(1.0, total_speech / total_duration)
    minutes = total_duration / 60.0
    wpm = round(total_words / minutes, 1) if minutes > 0 else 0.0

    return {
        "total_speech_seconds": round(total_speech, 2),
        "speech_ratio": round(speech_ratio, 3),
        "words_per_minute": wpm,
        "is_dialogue_dense": wpm > 120.0
    }
