import re
from typing import List, Dict, Any

def split_into_sentences(text: str) -> List[str]:
    """Splits raw text into natural sentences using punctuation and capitalization boundaries."""
    sentences = re.split(r'(?<=[.?!])\s+', text.strip())
    return [s.strip() for s in sentences if s.strip()]

def format_transcript_full_text(segments: List[Dict[str, Any]]) -> str:
    """Concatenates validated segments into clean continuous text."""
    parts = []
    for s in segments:
        txt = s.get("text", "").strip()
        if txt:
            parts.append(txt)
    return " ".join(parts)
