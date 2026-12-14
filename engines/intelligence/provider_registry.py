"""
Creator Engine — Provider-Independent AI Adapter Registry (`engines.intelligence.provider_registry`)
Strict requirements:
- Zero hardcoded paid API keys or mandatory cloud APIs.
- Honest reporting of live local/BYOK/Gemini provider availability vs unconfigured/unavailable.
- Never simulates AI responses as genuine generative output; deterministic mode is labeled explicitly.
- Supports prompt versioning, request timeouts, single 429 retry, and opt-in fallback metadata.
"""

from __future__ import annotations

import asyncio
import json
import os
import time
from typing import Any, Dict, List, Optional

import httpx

PROMPT_VERSION = "v1.1.0"


class AIProviderUnavailableError(RuntimeError):
    """Raised when an AI-backed generation mode is explicitly requested but no configured provider is live."""


def _is_valid_secret(val: str) -> bool:
    s = val.strip()
    return bool(s and not s.startswith(("your-", "replace-", "changeme")) and len(s) >= 16)


async def get_ai_provider_status() -> Dict[str, Any]:
    """Inspect live availability of deterministic engine, local Ollama, BYOK OpenAI-compatible, and Google Gemini."""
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
    byok_configured = _is_valid_secret(byok_key)

    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    gemini_configured = _is_valid_secret(gemini_key)

    return {
        "prompt_version": PROMPT_VERSION,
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
        "gemini": {
            "configured": gemini_configured,
            "model": gemini_model,
            "secret_exposed": False,
        },
    }


def _build_deterministic_copy(
    topic: str,
    objective: str,
    doc_type: str,
    brand_name: str,
    tone: str,
    cta: str,
    language: str,
    fallback_used: bool = False,
) -> Dict[str, Any]:
    t0 = time.perf_counter()
    clean_topic = " ".join(topic.strip().split())
    clean_obj = " ".join(objective.strip().split())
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
        "generation_mode": "deterministic_fallback" if fallback_used else "deterministic_rule_engine",
        "ai_generated": False,
        "fallback_used": fallback_used,
        "prompt_version": PROMPT_VERSION,
        "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "title": clean_topic[:120],
        "body": body,
        "hooks": hooks,
        "hashtags": hashtags,
        "language": language,
    }


async def _post_with_rate_limit_retry(
    client: httpx.AsyncClient,
    url: str,
    headers: Optional[Dict[str, str]],
    payload: Dict[str, Any],
) -> httpx.Response:
    resp = await client.post(url, headers=headers or {}, json=payload)
    if resp.status_code == 429:
        await asyncio.sleep(1.0)
        resp = await client.post(url, headers=headers or {}, json=payload)
    resp.raise_for_status()
    return resp


async def generate_structured_copy(
    topic: str,
    objective: str,
    doc_type: str = "social_caption",
    brand_name: str = "Creator Brand",
    tone: str = "authoritative",
    cta: str = "Learn More",
    language: str = "en",
    mode: str = "deterministic",
    model_override: Optional[str] = None,
    timeout_seconds: float = 30.0,
    allow_deterministic_fallback: bool = False,
) -> Dict[str, Any]:
    """
    Generate structured marketing copy.
    - mode='deterministic': Pure rule-based template structuring (`ai_generated=False`).
    - mode='ollama' | 'byok' | 'gemini': Calls configured provider; raises AIProviderUnavailableError
      unless `allow_deterministic_fallback=True`, in which case fallback is explicitly flagged.
    """
    req_mode = (mode or "deterministic").strip().lower()
    clean_topic = " ".join(topic.strip().split())
    clean_obj = " ".join(objective.strip().split())

    if req_mode == "deterministic":
        return _build_deterministic_copy(
            topic=clean_topic,
            objective=clean_obj,
            doc_type=doc_type,
            brand_name=brand_name,
            tone=tone,
            cta=cta,
            language=language,
            fallback_used=False,
        )

    prompt = (
        f"[Prompt {PROMPT_VERSION}] Return strict JSON object with keys: title, body, hooks (3 short strings), hashtags (3 tags).\n"
        f"Brand: {brand_name}\nTone: {tone}\nDocType: {doc_type}\nTopic: {clean_topic}\n"
        f"Objective: {clean_obj}\nCTA: {cta}\nLanguage: {language}"
    )

    t0 = time.perf_counter()
    try:
        if req_mode == "ollama":
            status = await get_ai_provider_status()
            if not status["ollama_local"]["available"]:
                raise AIProviderUnavailableError(
                    "Local Ollama provider is not running or has no pulled models on configured OLLAMA_BASE_URL."
                )
            ollama_url = status["ollama_local"]["base_url"]
            model = model_override or status["ollama_local"]["models"][0]
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                r = await _post_with_rate_limit_retry(
                    client,
                    f"{ollama_url}/api/generate",
                    headers=None,
                    payload={"model": model, "prompt": prompt, "stream": False, "format": "json"},
                )
                parsed = json.loads(r.json().get("response", "{}"))
                if not isinstance(parsed, dict) or not parsed.get("body"):
                    raise AIProviderUnavailableError("Ollama returned invalid JSON copy structure.")
                return {
                    "generation_mode": f"ollama:{model}",
                    "ai_generated": True,
                    "fallback_used": False,
                    "prompt_version": PROMPT_VERSION,
                    "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                    "title": str(parsed.get("title") or clean_topic)[:120],
                    "body": str(parsed["body"]),
                    "hooks": [str(x) for x in parsed.get("hooks", [])][:5],
                    "hashtags": [str(x) for x in parsed.get("hashtags", [])][:6],
                    "language": language,
                }

        if req_mode == "byok":
            status = await get_ai_provider_status()
            if not status["byok_cloud"]["configured"]:
                raise AIProviderUnavailableError(
                    "BYOK AI provider key (AI_PROVIDER_API_KEY) is not configured on the server."
                )
            api_key = os.getenv("AI_PROVIDER_API_KEY", "").strip()
            base_url = status["byok_cloud"]["base_url"]
            model = model_override or status["byok_cloud"]["model"]
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                r = await _post_with_rate_limit_retry(
                    client,
                    f"{base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {api_key}"},
                    payload={
                        "model": model,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": "Respond ONLY with valid JSON: {title, body, hooks, hashtags}."},
                            {"role": "user", "content": prompt},
                        ],
                    },
                )
                content = r.json()["choices"][0]["message"]["content"]
                parsed = json.loads(content)
                return {
                    "generation_mode": f"byok:{model}",
                    "ai_generated": True,
                    "fallback_used": False,
                    "prompt_version": PROMPT_VERSION,
                    "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                    "title": str(parsed.get("title") or clean_topic)[:120],
                    "body": str(parsed["body"]),
                    "hooks": [str(x) for x in parsed.get("hooks", [])][:5],
                    "hashtags": [str(x) for x in parsed.get("hashtags", [])][:6],
                    "language": language,
                }

        if req_mode == "gemini":
            status = await get_ai_provider_status()
            if not status["gemini"]["configured"]:
                raise AIProviderUnavailableError(
                    "Google Gemini API key (GEMINI_API_KEY) is not configured on the server."
                )
            gem_key = os.getenv("GEMINI_API_KEY", "").strip()
            model = model_override or status["gemini"]["model"]
            endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                r = await _post_with_rate_limit_retry(
                    client,
                    endpoint,
                    headers={"x-goog-api-key": gem_key, "Content-Type": "application/json"},
                    payload={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"responseMimeType": "application/json"},
                    },
                )
                text_resp = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(text_resp)
                if not isinstance(parsed, dict) or not parsed.get("body"):
                    raise AIProviderUnavailableError("Gemini returned invalid JSON copy structure.")
                return {
                    "generation_mode": f"gemini:{model}",
                    "ai_generated": True,
                    "fallback_used": False,
                    "prompt_version": PROMPT_VERSION,
                    "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                    "title": str(parsed.get("title") or clean_topic)[:120],
                    "body": str(parsed["body"]),
                    "hooks": [str(x) for x in parsed.get("hooks", [])][:5],
                    "hashtags": [str(x) for x in parsed.get("hashtags", [])][:6],
                    "language": language,
                }

        raise ValueError(f"Unsupported generation mode '{mode}'. Use 'deterministic', 'ollama', 'byok', or 'gemini'.")
    except AIProviderUnavailableError:
        if allow_deterministic_fallback:
            return _build_deterministic_copy(
                topic=clean_topic,
                objective=clean_obj,
                doc_type=doc_type,
                brand_name=brand_name,
                tone=tone,
                cta=cta,
                language=language,
                fallback_used=True,
            )
        raise
    except Exception as exc:
        if allow_deterministic_fallback:
            return _build_deterministic_copy(
                topic=clean_topic,
                objective=clean_obj,
                doc_type=doc_type,
                brand_name=brand_name,
                tone=tone,
                cta=cta,
                language=language,
                fallback_used=True,
            )
        raise AIProviderUnavailableError(f"AI provider ({req_mode}) request failed: {exc}") from exc
