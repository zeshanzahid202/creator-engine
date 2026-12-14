"""
Creator Engine — Provider-Independent AI Adapter Registry (`engines.intelligence.provider_registry`)
Strict requirements:
- Zero hardcoded paid API keys or mandatory cloud APIs.
- Honest reporting of live local/BYOK provider availability vs unavailable.
- Never simulates AI responses as genuine generative output; deterministic template mode is labeled explicitly.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

import httpx


class AIProviderUnavailableError(RuntimeError):
    """Raised when an AI-backed generation mode is explicitly requested but no configured provider is live."""


async def get_ai_provider_status() -> Dict[str, Any]:
    """Inspect live availability of optional local Ollama and server-configured BYOK OpenAI-compatible endpoints."""
    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2:latest")
    ollama_available = False
    ollama_models: List[str] = []

    try:
        async with httpx.AsyncClient(timeout=1.5) as client:
            resp = await client.get(f"{ollama_url}/api/tags")
            if resp.status_code == 200:
                data = resp.json()
                ollama_models = [m.get("name") for m in data.get("models", []) if m.get("name")]
                ollama_available = len(ollama_models) > 0
    except Exception:
        ollama_available = False

    byok_key = os.getenv("AI_PROVIDER_API_KEY", "").strip()
    byok_base = os.getenv("AI_PROVIDER_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    byok_model = os.getenv("AI_PROVIDER_MODEL", "gpt-4o-mini")
    byok_configured = bool(byok_key and not byok_key.startswith("your-") and len(byok_key) >= 16)

    return {
        "deterministic_rule_engine": {
            "available": True,
            "mode": "deterministic_rule_engine",
            "cost": "PKR 0",
        },
        "ollama_local": {
            "available": ollama_available,
            "base_url": ollama_url,
            "models": ollama_models,
            "default_model": ollama_model,
        },
        "byok_cloud": {
            "configured": byok_configured,
            "base_url": byok_base,
            "model": byok_model,
            "secret_exposed": False,
        },
    }


async def generate_structured_copy(
    topic: str,
    objective: str,
    doc_type: str = "social_caption",
    brand_name: str = "Creator Brand",
    tone: str = "authoritative",
    cta: str = "Learn More",
    language: str = "en",
    mode: str = "deterministic",
) -> Dict[str, Any]:
    """
    Generate structured marketing copy.
    - mode='deterministic': Runs pure rule-based template structuring (`generation_mode='deterministic_rule_engine'`).
    - mode='ollama' | 'byok': Calls real configured provider; raises AIProviderUnavailableError on missing provider/error.
    """
    req_mode = (mode or "deterministic").strip().lower()
    clean_topic = " ".join(topic.strip().split())
    clean_obj = " ".join(objective.strip().split())

    if req_mode == "deterministic":
        hooks = [
            f"{brand_name}: {clean_topic}",
            f"Built for {clean_obj}: {clean_topic}",
            f"Why teams choose {brand_name} for {clean_topic}",
        ]
        if doc_type == "ad_copy":
            body = f"{clean_topic}. Designed around {clean_obj} in a {tone} voice. {cta}."
        elif doc_type == "email":
            body = (
                f"Subject: {clean_topic}\n\n"
                f"Intro: {brand_name} helps achieve {clean_obj}.\n"
                f"Primary Action: {cta}."
            )
        elif doc_type == "script":
            body = (
                f"[0:00 Hook] {hooks[0]}\n"
                f"[0:05 Value] Focus cleanly on {clean_obj}.\n"
                f"[0:12 CTA] {cta}."
            )
        else:
            body = f"{clean_topic} — {clean_obj}. {cta}."

        slug_tag = "".join(ch for ch in clean_topic.title() if ch.isalnum())[:22] or "Campaign"
        brand_tag = "".join(ch for ch in brand_name.title() if ch.isalnum())[:18] or "Brand"
        hashtags = [f"#{brand_tag}", f"#{slug_tag}", "#CreativeAutomation"]

        return {
            "generation_mode": "deterministic_rule_engine",
            "ai_generated": False,
            "title": clean_topic[:120],
            "body": body,
            "hooks": hooks,
            "hashtags": hashtags,
            "language": language,
        }

    if req_mode == "ollama":
        status = await get_ai_provider_status()
        if not status["ollama_local"]["available"]:
            raise AIProviderUnavailableError(
                "Local Ollama provider is not running or has no pulled models on configured OLLAMA_BASE_URL."
            )
        ollama_url = status["ollama_local"]["base_url"]
        model = status["ollama_local"]["models"][0]
        prompt = (
            f"Return JSON with keys title, body, hooks (array of 3 strings), hashtags (array of 3 strings).\n"
            f"Brand: {brand_name}\nTone: {tone}\nDocType: {doc_type}\nTopic: {clean_topic}\nObjective: {clean_obj}\nCTA: {cta}\nLanguage: {language}"
        )
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                r = await client.post(
                    f"{ollama_url}/api/generate",
                    json={"model": model, "prompt": prompt, "stream": False, "format": "json"},
                )
                r.raise_for_status()
                parsed = json.loads(r.json().get("response", "{}"))
                if not isinstance(parsed, dict) or not parsed.get("body"):
                    raise AIProviderUnavailableError("Ollama returned invalid JSON copy structure.")
                return {
                    "generation_mode": f"ollama:{model}",
                    "ai_generated": True,
                    "title": str(parsed.get("title") or clean_topic)[:120],
                    "body": str(parsed["body"]),
                    "hooks": [str(x) for x in parsed.get("hooks", [])][:5],
                    "hashtags": [str(x) for x in parsed.get("hashtags", [])][:6],
                    "language": language,
                }
        except AIProviderUnavailableError:
            raise
        except Exception as exc:
            raise AIProviderUnavailableError(f"Ollama request failed: {exc}") from exc

    if req_mode == "byok":
        status = await get_ai_provider_status()
        if not status["byok_cloud"]["configured"]:
            raise AIProviderUnavailableError(
                "BYOK AI provider key (AI_PROVIDER_API_KEY) is not configured on the server."
            )
        api_key = os.getenv("AI_PROVIDER_API_KEY", "").strip()
        base_url = status["byok_cloud"]["base_url"]
        model = status["byok_cloud"]["model"]
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                r = await client.post(
                    f"{base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    json={
                        "model": model,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": "Respond ONLY with valid JSON: {title, body, hooks, hashtags}."},
                            {
                                "role": "user",
                                "content": f"Brand: {brand_name}, Tone: {tone}, Type: {doc_type}, Topic: {clean_topic}, Objective: {clean_obj}, CTA: {cta}",
                            },
                        ],
                    },
                )
                r.raise_for_status()
                content = r.json()["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                return {
                    "generation_mode": f"byok:{model}",
                    "ai_generated": True,
                    "title": str(parsed.get("title") or clean_topic)[:120],
                    "body": str(parsed["body"]),
                    "hooks": [str(x) for x in parsed.get("hooks", [])][:5],
                    "hashtags": [str(x) for x in parsed.get("hashtags", [])][:6],
                    "language": language,
                }
        except Exception as exc:
            raise AIProviderUnavailableError(f"BYOK AI provider request failed: {exc}") from exc

    raise ValueError(f"Unsupported generation mode '{mode}'. Use 'deterministic', 'ollama', or 'byok'.")
