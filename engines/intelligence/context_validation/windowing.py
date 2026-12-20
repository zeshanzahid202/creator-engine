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


def estimate_token_count(text: str) -> int:
    """Deterministic lightweight token estimator (~4 chars per token)."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def chunk_text_for_context(text: str, max_tokens: int = 2000, overlap_tokens: int = 120) -> List[str]:
    """Split long documents cleanly along word boundaries to fit context budgets."""
    words = (text or "").split()
    if not words:
        return []
    max_words = max(40, int(max_tokens * 0.75))
    overlap_words = max(0, min(max_words // 3, int(overlap_tokens * 0.75)))
    chunks: List[str] = []
    idx = 0
    while idx < len(words):
        chunk = " ".join(words[idx : idx + max_words])
        chunks.append(chunk)
        if idx + max_words >= len(words):
            break
        idx += max(1, max_words - overlap_words)
    return chunks


class ContextWindowManager:
    """Manages prompt/conversation context budgets without silent truncation surprises."""

    def __init__(self, default_max_tokens: int = 8192, reserved_output_tokens: int = 1024):
        self.default_max_tokens = default_max_tokens
        self.reserved_output_tokens = reserved_output_tokens

    def fit_conversation(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str = "",
        max_context_tokens: int | None = None,
        reserved_output_tokens: int | None = None,
    ) -> Dict[str, Any]:
        limit = max(512, int(max_context_tokens or self.default_max_tokens))
        reserve = max(128, min(limit // 2, int(reserved_output_tokens or self.reserved_output_tokens)))
        input_budget = max(256, limit - reserve)

        sys_text = system_prompt or ""
        sys_tokens = estimate_token_count(sys_text)
        remaining = max(128, input_budget - sys_tokens)

        kept_reversed: List[Dict[str, str]] = []
        used_tokens = sys_tokens
        truncated_count = 0

        for msg in reversed(messages or []):
            role = str(msg.get("role") or "user")
            content = str(msg.get("content") or "")
            msg_tokens = estimate_token_count(content) + 4
            if used_tokens + msg_tokens <= input_budget or not kept_reversed:
                if msg_tokens > remaining and not kept_reversed:
                    max_chars = max(120, remaining * 4 - 24)
                    content = content[:max_chars] + "..."
                    msg_tokens = estimate_token_count(content) + 4
                kept_reversed.append({"role": role, "content": content})
                used_tokens += msg_tokens
            else:
                truncated_count += 1

        trimmed = list(reversed(kept_reversed))
        if truncated_count > 0:
            summary_note = f"[Earlier context omitted: {truncated_count} older turn(s) compacted to stay within {limit}-token window.]"
            sys_text = f"{sys_text}\n\n{summary_note}".strip()
            used_tokens += estimate_token_count(summary_note)

        return {
            "system_prompt": sys_text,
            "messages": trimmed,
            "truncated_count": truncated_count,
            "estimated_input_tokens": used_tokens,
            "max_context_tokens": limit,
            "input_budget_tokens": input_budget,
        }


context_window_manager = ContextWindowManager()
