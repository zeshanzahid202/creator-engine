import asyncio
from typing import List, Dict, Any, Optional
from engines.intelligence.context_validation.windowing import create_semantic_windows
from engines.intelligence.providers.ollama_provider import OllamaProvider
from engines.intelligence.semantic_analysis.semantic_ranker import score_semantic_candidate
from engines.intelligence.title_generation.metadata_generator import generate_metadata_for_highlight
from engines.clipping.boundaries.refiner import refine_clip_boundaries
from engines.clipping.deduplication.deduplicator import deduplicate_candidates

async def generate_clip_candidates(
    transcript_segments: List[Dict[str, Any]],
    silences: List[Dict[str, float]],
    scenes: List[Dict[str, Any]],
    media_duration: float,
    max_clips: int = 5,
    min_clip_duration: float = 15.0,
    max_clip_duration: float = 60.0,
    target_platform: str = "tiktok",
    ollama_provider: Optional[OllamaProvider] = None
) -> List[Dict[str, Any]]:
    """
    Main candidate generation pipeline:
    1. Creates overlapping semantic windows from transcript.
    2. Evaluates each window via local Ollama or deterministic ranker.
    3. Refines start/end times using silence pauses and visual scene boundaries.
    4. Generates metadata (title, summary, hook, hashtags).
    5. Deduplicates candidates and returns top ranked clips.
    """
    if not transcript_segments:
        return []

    # 1. Semantic windows
    windows = create_semantic_windows(
        transcript_segments,
        target_window_duration=min(max_clip_duration, 45.0),
        overlap_duration=12.0
    )

    ollama_available = False
    if ollama_provider:
        status = await ollama_provider.check_availability()
        ollama_available = status.get("available", False)

    raw_candidates = []

    for idx, win in enumerate(windows):
        text = win["text"]
        w_start = win["start_time"]
        w_end = win["end_time"]
        dur = w_end - w_start

        # Refine boundaries with silence & scene cuts
        refined = refine_clip_boundaries(
            start_time=w_start,
            end_time=w_end,
            silences=silences,
            scenes=scenes,
            min_duration=min_clip_duration,
            max_duration=max_clip_duration,
            media_duration=media_duration
        )

        # Quality scoring
        ollama_result = None
        if ollama_available:
            ollama_result = await ollama_provider.analyze_highlight_window(
                window_text=text,
                start_time=refined["start_time"],
                end_time=refined["end_time"],
                target_platform=target_platform
            )

        if ollama_result and ollama_result.get("is_highlight"):
            score = int(ollama_result.get("score", 85))
            reasoning = ollama_result.get("reasoning", "Engaging highlight identified by local LLM.")
            title = ollama_result.get("title", f"Clip #{idx + 1}")
            hashtags = ollama_result.get("suggested_hashtags", ["#Viral", "#Shorts"])
            meta = generate_metadata_for_highlight(text, index=idx + 1)
            meta["title"] = title
            meta["suggested_hashtags"] = hashtags
        else:
            scored = score_semantic_candidate(
                text=text,
                duration=refined["duration"],
                target_platform=target_platform
            )
            score = scored["score"]
            reasoning = f"[Rule-based heuristic — Ollama unavailable] {scored['reasoning']}"
            meta = generate_metadata_for_highlight(text, index=idx + 1)

        raw_candidates.append({
            "start_time": refined["start_time"],
            "end_time": refined["end_time"],
            "duration_seconds": refined["duration"],
            "viral_score": score,
            "analysis_mode": "ollama_llm" if (ollama_result and ollama_result.get("is_highlight")) else "rule_based_heuristic",
            "hook_text": meta["hook_text"],
            "title": meta["title"],
            "topic_summary": meta["topic_summary"],
            "reasoning": reasoning,
            "suggested_hashtags": meta["suggested_hashtags"],
            "transcript_snippet": text[:200]
        })

    # 4. Deduplicate
    unique = deduplicate_candidates(raw_candidates, iou_threshold=0.35)

    # 5. Take top N highest quality candidates
    top_candidates = sorted(unique, key=lambda c: c["viral_score"], reverse=True)[:max_clips]
    top_candidates.sort(key=lambda c: c["start_time"])

    return top_candidates
