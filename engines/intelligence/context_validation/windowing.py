from typing import List, Dict, Any

def create_semantic_windows(
    segments: List[Dict[str, Any]],
    target_window_duration: float = 60.0,
    overlap_duration: float = 15.0
) -> List[Dict[str, Any]]:
    """
    Partitions transcript segments into overlapping temporal semantic windows.
    Guarantees that context spanning across segment boundaries is not lost.
    """
    if not segments:
        return []

    windows = []
    total_segments = len(segments)
    current_start_idx = 0

    while current_start_idx < total_segments:
        window_start_time = segments[current_start_idx]["start"]
        window_end_time = window_start_time + target_window_duration

        window_segments = []
        next_start_idx = total_segments

        for idx in range(current_start_idx, total_segments):
            seg = segments[idx]
            if seg["start"] <= window_end_time or len(window_segments) < 2:
                window_segments.append(seg)
                # Next window should start around window_start_time + (target - overlap)
                if seg["start"] >= (window_start_time + target_window_duration - overlap_duration) and next_start_idx == total_segments:
                    next_start_idx = idx
            else:
                if next_start_idx == total_segments:
                    next_start_idx = idx
                break

        if window_segments:
            combined_text = " ".join([s["text"] for s in window_segments])
            windows.append({
                "window_index": len(windows),
                "start_time": window_segments[0]["start"],
                "end_time": window_segments[-1]["end"],
                "duration": round(window_segments[-1]["end"] - window_segments[0]["start"], 2),
                "text": combined_text,
                "segments": window_segments
            })

        if next_start_idx <= current_start_idx or next_start_idx >= total_segments:
            current_start_idx += max(1, len(window_segments) // 2)
        else:
            current_start_idx = next_start_idx

    return windows
