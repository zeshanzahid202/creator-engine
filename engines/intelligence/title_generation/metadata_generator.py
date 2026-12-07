import re
from typing import Dict, Any, List

def generate_metadata_for_highlight(text: str, index: int = 1) -> Dict[str, Any]:
    """
    Generates editable AI metadata: title, hook, summary, and hashtags.
    """
    clean_text = text.strip()
    words = clean_text.split()

    # Title extraction: take first punchy clause or first 6-7 words
    first_sentence = re.split(r'[.?!]', clean_text)[0].strip()
    sentence_words = first_sentence.split()

    if len(sentence_words) <= 7 and len(sentence_words) >= 3:
        title = first_sentence
    elif len(words) >= 6:
        title = " ".join(words[:6]) + "..."
    else:
        title = f"Viral Clip Highlight #{index}"

    # Clean title
    title = re.sub(r'[^\w\s\'-]', '', title).strip().title()

    # Hook line: first ~10 words
    hook_quote = " ".join(words[:12]) + ("..." if len(words) > 12 else "")

    # Summary: up to 25 words
    summary = " ".join(words[:25]) + ("..." if len(words) > 25 else "")

    # Hashtags
    hashtags = ["#Creator", "#Shorts", "#Viral", "#Insights"]
    lower = clean_text.lower()
    if "ai" in lower or "tech" in lower:
        hashtags.append("#ArtificialIntelligence")
    if "business" in lower or "money" in lower or "growth" in lower:
        hashtags.append("#BusinessGrowth")
    if "podcast" in lower or "interview" in lower:
        hashtags.append("#PodcastClip")

    return {
        "title": title,
        "hook_text": hook_quote,
        "topic_summary": summary,
        "suggested_hashtags": hashtags[:5]
    }
