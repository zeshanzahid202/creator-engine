import re
from typing import Dict, Any, List

HOOK_TRIGGERS = [
    r"\bwhy\b", r"\bhow\b", r"\bwhat if\b", r"\bdid you know\b",
    r"\bthe secret\b", r"\bthe biggest\b", r"\bstop doing\b",
    r"\bdon't\b", r"\bnever\b", r"\bhere's how\b", r"\bhere is why\b",
    r"\bthe truth about\b", r"\bnumber one\b", r"\brule of\b",
    r"\blisten to this\b", r"\bpay attention\b", r"\bimagine\b"
]

INSIGHT_MARKERS = [
    r"\bbecause\b", r"\bstep\b", r"\bfirst\b", r"\bresult\b",
    r"\bstrategy\b", r"\bsystem\b", r"\bfound out\b", r"\brealized\b",
    r"\bkey\b", r"\bimportant\b", r"\bexample\b", r"\bproven\b"
]

def score_semantic_candidate(
    text: str,
    duration: float,
    target_platform: str = "tiktok",
    preferred_clip_length: str = "30-60s"
) -> Dict[str, Any]:
    """
    Computes an explainable quality score (0 to 100) based on:
    - Hook power (0-30 pts)
    - Information density & clarity (0-30 pts)
    - Duration optimality (0-25 pts)
    - Sentence structure & cohesion (0-15 pts)
    """
    clean_text = text.strip()
    words = clean_text.split()
    word_count = len(words)

    if word_count < 10 or duration < 5.0:
        return {
            "score": 40,
            "hook_strength": 10,
            "density_score": 10,
            "duration_score": 10,
            "structure_score": 10,
            "reasoning": "Segment is too brief or lacks sufficient conversational density."
        }

    # 1. Hook Score (0-30)
    hook_score = 10
    lower_first_part = " ".join(words[:15]).lower()
    for pattern in HOOK_TRIGGERS:
        if re.search(pattern, lower_first_part):
            hook_score += 15
            break
    if "?" in clean_text[:80]: # Early question hook
        hook_score += 5
    hook_score = min(30, hook_score)

    # 2. Information Density (0-30)
    density_score = 10
    lower_full = clean_text.lower()
    insight_hits = 0
    for pattern in INSIGHT_MARKERS:
        if re.search(pattern, lower_full):
            insight_hits += 1
    density_score += min(15, insight_hits * 4)
    if word_count > 35:
        density_score += 5
    density_score = min(30, density_score)

    # 3. Duration Score (0-25)
    duration_score = 15
    if 20.0 <= duration <= 55.0:
        duration_score = 25 # Sweet spot for Shorts/Reels/TikTok
    elif 15.0 <= duration < 20.0 or 55.0 < duration <= 75.0:
        duration_score = 20
    elif 10.0 <= duration < 15.0 or 75.0 < duration <= 90.0:
        duration_score = 14
    else:
        duration_score = 8

    # 4. Sentence Structure (0-15)
    structure_score = 5
    if clean_text[0].isupper():
        structure_score += 5
    if clean_text[-1] in [".", "!", "?"]:
        structure_score += 5

    total_score = hook_score + density_score + duration_score + structure_score
    total_score = max(50, min(98, total_score))

    # Explainable rationale
    reasons = []
    if hook_score >= 25:
        reasons.append("High-impact opening statement / hook")
    if density_score >= 22:
        reasons.append("Clear explanatory insights with high information value")
    if duration_score >= 22:
        reasons.append("Optimal retention length for mobile vertical feed")

    rationale = " • ".join(reasons) if reasons else "Cohesive conversational segment with good narrative flow."

    return {
        "score": total_score,
        "hook_strength": hook_score,
        "density_score": density_score,
        "duration_score": duration_score,
        "structure_score": structure_score,
        "reasoning": rationale
    }
