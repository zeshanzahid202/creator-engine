from typing import List, Dict, Any

def compute_temporal_iou(start_a: float, end_a: float, start_b: float, end_b: float) -> float:
    """Computes Intersection-over-Union (IoU) of two time spans."""
    intersection = max(0.0, min(end_a, end_b) - max(start_a, start_b))
    union = max(end_a, end_b) - min(start_a, start_b)
    if union <= 0:
        return 0.0
    return intersection / union

def deduplicate_candidates(
    candidates: List[Dict[str, Any]],
    iou_threshold: float = 0.40
) -> List[Dict[str, Any]]:
    """
    Prunes overlapping candidate highlights.
    Sorts by viral/quality score descending and keeps higher-scoring unique clips.
    """
    sorted_cands = sorted(candidates, key=lambda c: c.get("viral_score", 0), reverse=True)
    kept: List[Dict[str, Any]] = []

    for cand in sorted_cands:
        s1 = cand["start_time"]
        e1 = cand["end_time"]
        overlap = False

        for existing in kept:
            s2 = existing["start_time"]
            e2 = existing["end_time"]
            iou = compute_temporal_iou(s1, e1, s2, e2)
            if iou > iou_threshold:
                overlap = True
                break

        if not overlap:
            kept.append(cand)

    # Re-sort kept candidates by start_time for chronological presentation
    kept.sort(key=lambda c: c["start_time"])
    return kept
