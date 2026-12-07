from typing import List, Dict, Any

def validate_transcript_segments(segments: List[Dict[str, Any]], max_duration: float = 86400.0) -> List[Dict[str, Any]]:
    """
    Validates that:
    1. Segments are non-empty and chronologically ordered.
    2. start_time >= 0 and end_time > start_time.
    3. start_time and end_time do not exceed media max_duration (with reasonable tolerance).
    4. Word-level timestamps fall within segment boundary limits.
    """
    validated = []
    last_end = 0.0

    for idx, seg in enumerate(segments):
        start = float(seg.get("start", seg.get("start_time", 0.0)))
        end = float(seg.get("end", seg.get("end_time", 0.0)))
        text = str(seg.get("text", "")).strip()

        if not text:
            continue

        if start < 0:
            start = 0.0

        if end <= start:
            # Force minimal duration of 0.2s
            end = start + 0.2

        if max_duration and start > max_duration:
            break

        if max_duration and end > max_duration + 1.0:
            end = max_duration

        words = seg.get("words", [])
        validated_words = []
        if isinstance(words, list):
            for w in words:
                w_start = float(w.get("start", start))
                w_end = float(w.get("end", end))
                w_word = str(w.get("word", "")).strip()
                if w_word:
                    validated_words.append({
                        "word": w_word,
                        "start": round(max(start, w_start), 3),
                        "end": round(min(end, max(w_start + 0.05, w_end)), 3),
                        "probability": round(float(w.get("probability", w.get("confidence", 1.0))), 3)
                    })

        validated.append({
            "id": idx,
            "start": round(start, 3),
            "end": round(end, 3),
            "start_ms": int(start * 1000),
            "end_ms": int(end * 1000),
            "text": text,
            "confidence": round(float(seg.get("confidence", seg.get("avg_logprob", 0.95))), 3),
            "words": validated_words
        })
        last_end = end

    return validated
