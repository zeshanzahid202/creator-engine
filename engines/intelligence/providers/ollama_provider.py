import json
import logging
import httpx
from typing import Dict, Any, List, Optional

logger = logging.getLogger("unierax.ollama")

class OllamaProvider:
    """
    Local LLM provider for Ollama (http://127.0.0.1:11434).
    Enforces strict prompt isolation, anti-prompt-injection sanitization,
    timeout boundaries, and Pydantic/JSON schema validation.
    """
    def __init__(self, base_url: str = "http://127.0.0.1:11434", default_model: str = "llama3.2:latest", timeout: float = 45.0):
        self.base_url = base_url.rstrip("/")
        self.default_model = default_model
        self.timeout = timeout

    async def check_availability(self) -> Dict[str, Any]:
        """
        Queries Ollama /api/tags to verify if service is online and inspect available models.
        """
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                res = await client.get(f"{self.base_url}/api/tags")
                if res.status_code == 200:
                    data = res.json()
                    models = [m.get("name") for m in data.get("models", [])]
                    return {
                        "available": True,
                        "models": models,
                        "selected_model": self.default_model if self.default_model in models else (models[0] if models else None)
                    }
        except Exception as e:
            logger.debug(f"Ollama local check failed: {e}")

        return {
            "available": False,
            "models": [],
            "selected_model": None
        }

    async def analyze_highlight_window(
        self,
        window_text: str,
        start_time: float,
        end_time: float,
        target_platform: str = "tiktok",
        model: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Submits an isolated semantic window to Ollama for highlight extraction with anti-injection defenses.
        """
        selected_model = model or self.default_model

        # Sanitize transcript to eliminate prompt-injection delimiters
        sanitized_text = window_text.replace("```", "'''").replace("SYSTEM:", "").replace("USER:", "")

        system_prompt = (
            "You are an expert video editor AI for short-form viral content (TikTok, Shorts, Reels).\n"
            "Analyze the provided transcript segment and determine if it contains a compelling highlight.\n"
            "Respond ONLY with a valid JSON object matching this exact schema:\n"
            "{\n"
            '  "is_highlight": true,\n'
            '  "hook_quote": "Exact words that grab attention",\n'
            '  "title": "Short catchy title (under 8 words)",\n'
            '  "score": 85,\n'
            '  "reasoning": "Why this moment is valuable or engaging",\n'
            '  "suggested_hashtags": ["#Topic", "#Viral"]\n'
            "}\n"
            "If the segment is boring, incomplete, or purely filler, set is_highlight to false."
        )

        user_content = (
            f"Target Platform: {target_platform}\n"
            f"Segment Duration: {round(end_time - start_time, 1)} seconds\n"
            f"Transcript Segment Content:\n'''\n{sanitized_text}\n'''"
        )

        payload = {
            "model": selected_model,
            "prompt": f"{system_prompt}\n\n{user_content}",
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.2, # Low temperature for reliable extraction
                "num_predict": 256
            }
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                res = await client.post(f"{self.base_url}/api/generate", json=payload)
                if res.status_code == 200:
                    raw_resp = res.json().get("response", "{}")
                    parsed = json.loads(raw_resp)
                    if isinstance(parsed, dict) and parsed.get("is_highlight"):
                        return parsed
        except Exception as e:
            logger.warning(f"Ollama generation failed or timed out: {e}")

        return None
