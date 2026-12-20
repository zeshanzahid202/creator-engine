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
from typing import Any, AsyncIterator, Dict, List, Optional

import httpx

PROMPT_VERSION = "v1.2.0"

# Session-scoped runtime configuration overrides (strictly non-persistent in DB/disk)
_RUNTIME_CONFIG: Dict[str, Any] = {
    "ollama_base_url": None,
    "ollama_model": None,
    "byok_base_url": None,
    "byok_model": None,
    "byok_api_key": None,
    "gemini_model": None,
    "gemini_api_key": None,
    "default_timeout_seconds": 30.0,
}


class AIProviderUnavailableError(RuntimeError):
    """Raised when an AI-backed generation mode is explicitly requested but no configured provider is live."""

    def __init__(self, message: str, error_class: str = "PROVIDER_ERROR"):
        super().__init__(message)
        self.error_class = error_class


def _is_valid_secret(val: str) -> bool:
    s = val.strip()
    return bool(s and not s.startswith(("your-", "replace-", "changeme")) and len(s) >= 16)


def _mask_secret(val: str) -> Optional[str]:
    s = val.strip()
    if len(s) < 8:
        return None
    return f"***{s[-4:]}"


def _vault_reg():
    from engines.intelligence.external_providers import external_provider_registry
    return external_provider_registry


def _resolve_ollama_url() -> str:
    return str(_RUNTIME_CONFIG.get("ollama_base_url") or os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")).rstrip("/")


def _resolve_ollama_model() -> str:
    vault_sel = None
    try:
        vault_sel = _vault_reg().get_selected_model("ollama")
    except Exception:
        vault_sel = None
    return str(_RUNTIME_CONFIG.get("ollama_model") or vault_sel or os.getenv("OLLAMA_MODEL", "llama3.2:latest")).strip()


def _resolve_byok() -> tuple[str, str, str]:
    base = str(_RUNTIME_CONFIG.get("byok_base_url") or os.getenv("AI_PROVIDER_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
    model = str(_RUNTIME_CONFIG.get("byok_model") or os.getenv("AI_PROVIDER_MODEL", "gpt-4o-mini")).strip()
    key = str(_RUNTIME_CONFIG.get("byok_api_key") or os.getenv("AI_PROVIDER_API_KEY", "")).strip()
    return base, model, key


def _resolve_gemini() -> tuple[str, str]:
    vault_model = None
    vault_key = ""
    try:
        reg = _vault_reg()
        vault_model = reg.get_selected_model("gemini")
        if not reg.is_disabled("gemini"):
            vault_key = (reg.get_secret("gemini") or "").strip()
    except Exception:
        vault_model = None
        vault_key = ""
    model = str(_RUNTIME_CONFIG.get("gemini_model") or vault_model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")).strip()
    key = str(_RUNTIME_CONFIG.get("gemini_api_key") or os.getenv("GEMINI_API_KEY", "") or vault_key).strip()
    return model, key


def classify_provider_error(exc: Exception) -> str:
    if isinstance(exc, AIProviderUnavailableError):
        return exc.error_class
    if isinstance(exc, httpx.TimeoutException):
        return "TIMEOUT"
    if isinstance(exc, httpx.ConnectError):
        return "CONNECTION_ERROR"
    if isinstance(exc, httpx.HTTPStatusError):
        code = exc.response.status_code
        if code in (401, 403):
            return "AUTH_ERROR"
        if code == 429:
            return "RATE_LIMIT"
        return f"HTTP_{code}"
    if isinstance(exc, json.JSONDecodeError):
        return "INVALID_RESPONSE"
    return "PROVIDER_ERROR"


def configure_provider_runtime(updates: Dict[str, Any]) -> Dict[str, Any]:
    """Update session-only AI provider settings without writing credentials to disk or returning raw keys."""
    from engines.security.guards import validate_public_http_url

    for url_field, allow_local in (("ollama_base_url", True), ("byok_base_url", False)):
        if url_field in updates and updates[url_field] is not None:
            raw_u = str(updates[url_field]).strip().rstrip("/")
            if raw_u:
                validate_public_http_url(raw_u, allow_localhost=allow_local, resolve_dns=False)

    for field in (
        "ollama_base_url",
        "ollama_model",
        "byok_base_url",
        "byok_model",
        "byok_api_key",
        "gemini_model",
        "gemini_api_key",
    ):
        if field in updates:
            raw = updates[field]
            _RUNTIME_CONFIG[field] = str(raw).strip() if raw is not None and str(raw).strip() else None
    if "default_timeout_seconds" in updates and updates["default_timeout_seconds"] is not None:
        _RUNTIME_CONFIG["default_timeout_seconds"] = max(2.0, min(120.0, float(updates["default_timeout_seconds"])))
    byok_base, byok_model, byok_key = _resolve_byok()
    gem_model, gem_key = _resolve_gemini()
    return {
        "prompt_version": PROMPT_VERSION,
        "ollama_base_url": _resolve_ollama_url(),
        "ollama_model": _resolve_ollama_model(),
        "byok_base_url": byok_base,
        "byok_model": byok_model,
        "byok_configured": _is_valid_secret(byok_key),
        "byok_key_hint": _mask_secret(byok_key) if _is_valid_secret(byok_key) else None,
        "gemini_model": gem_model,
        "gemini_configured": _is_valid_secret(gem_key),
        "gemini_key_hint": _mask_secret(gem_key) if _is_valid_secret(gem_key) else None,
        "default_timeout_seconds": _RUNTIME_CONFIG["default_timeout_seconds"],
    }


async def get_ai_provider_status() -> Dict[str, Any]:
    """Inspect live availability of deterministic engine, local Ollama, BYOK OpenAI-compatible, and Google Gemini."""
    ollama_url = _resolve_ollama_url()
    ollama_model = _resolve_ollama_model()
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

    byok_base, byok_model, byok_key = _resolve_byok()
    byok_configured = _is_valid_secret(byok_key)

    gemini_model, gemini_key = _resolve_gemini()
    gemini_configured = _is_valid_secret(gemini_key)

    vault_bridge: Dict[str, Any] = {}
    try:
        reg = _vault_reg()
        v_settings = reg.get_settings()
        vault_bridge = {
            "offline_mode": bool(v_settings.get("offline_mode", False)),
            "local_only_mode": bool(v_settings.get("local_only_mode", False)),
            "free_only_mode": bool(v_settings.get("free_only_mode", True)),
            "ai_fallback_order": list(v_settings.get("ai_fallback_order", [])),
            "quota_limits": dict(v_settings.get("quota_limits") or {}),
            "configured_providers": [
                pid
                for pid in ("ollama", "groq", "gemini", "openrouter", "huggingface")
                if (pid == "ollama" and ollama_available) or (pid != "ollama" and bool(reg.get_secret(pid)))
            ],
        }
    except Exception:
        vault_bridge = {}

    return {
        "prompt_version": PROMPT_VERSION,
        "default_timeout_seconds": _RUNTIME_CONFIG["default_timeout_seconds"],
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
            "key_hint": _mask_secret(byok_key) if byok_configured else None,
            "secret_exposed": False,
        },
        "gemini": {
            "configured": gemini_configured,
            "model": gemini_model,
            "key_hint": _mask_secret(gemini_key) if gemini_configured else None,
            "secret_exposed": False,
        },
        "unified_vault": vault_bridge,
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
            base_url, cfg_model, api_key = _resolve_byok()
            if not _is_valid_secret(api_key):
                raise AIProviderUnavailableError(
                    "BYOK AI provider key (AI_PROVIDER_API_KEY) is not configured on the server.",
                    error_class="UNCONFIGURED",
                )
            model = model_override or cfg_model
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
            cfg_model, gem_key = _resolve_gemini()
            if not _is_valid_secret(gem_key):
                raise AIProviderUnavailableError(
                    "Google Gemini API key (GEMINI_API_KEY) is not configured on the server.",
                    error_class="UNCONFIGURED",
                )
            model = model_override or cfg_model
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
                    raise AIProviderUnavailableError("Gemini returned invalid JSON copy structure.", error_class="INVALID_RESPONSE")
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

        if req_mode in ("auto", "vault", "groq", "openrouter", "huggingface"):
            reg = _vault_reg()
            target_pid = None if req_mode in ("auto", "vault") else req_mode
            if target_pid and reg.is_disabled(target_pid):
                raise AIProviderUnavailableError(
                    f"Provider '{target_pid}' is disabled by active Offline/Policy mode.",
                    error_class="UNCONFIGURED",
                )
            try:
                res = await reg.generate_live(
                    prompt=prompt,
                    system_prompt="Respond ONLY with valid JSON: {title, body, hooks, hashtags}.",
                    provider_id=target_pid,
                    model=model_override,
                    temperature=0.4,
                    max_tokens=700,
                    json_mode=True,
                )
            except RuntimeError as exc:
                raise AIProviderUnavailableError(str(exc), error_class="UNCONFIGURED") from exc

            raw_text = (res.get("text") or "").strip()
            if raw_text.startswith("```"):
                raw_text = "\n".join(
                    line for line in raw_text.splitlines() if not line.strip().startswith("```")
                ).strip()
            try:
                parsed = json.loads(raw_text)
                if not isinstance(parsed, dict) or not parsed.get("body"):
                    parsed = {"title": clean_topic[:120], "body": raw_text, "hooks": [], "hashtags": []}
            except Exception:
                parsed = {"title": clean_topic[:120], "body": raw_text, "hooks": [], "hashtags": []}

            if not parsed.get("body"):
                raise AIProviderUnavailableError("Provider returned empty copy body.", error_class="INVALID_RESPONSE")

            return {
                "generation_mode": f"{res['provider']}:{res['model']}",
                "ai_generated": True,
                "fallback_used": False,
                "prompt_version": PROMPT_VERSION,
                "latency_ms": float(res.get("latency_ms") or round((time.perf_counter() - t0) * 1000.0, 2)),
                "title": str(parsed.get("title") or clean_topic)[:120],
                "body": str(parsed["body"]),
                "hooks": [str(x) for x in parsed.get("hooks", [])][:5],
                "hashtags": [str(x) for x in parsed.get("hashtags", [])][:6],
                "language": language,
            }

        raise ValueError(
            f"Unsupported generation mode '{mode}'. Use 'deterministic', 'auto', 'ollama', 'groq', 'openrouter', 'huggingface', 'byok', or 'gemini'."
        )
    except asyncio.CancelledError:
        raise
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
        from engines.security.guards import redact_secrets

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
        raise AIProviderUnavailableError(
            f"AI provider ({req_mode}) request failed: {redact_secrets(exc)}",
            error_class=classify_provider_error(exc),
        ) from exc


async def test_provider_connection(provider: str, timeout_seconds: float = 5.0) -> Dict[str, Any]:
    """Perform live reachability, model discovery, and error classification without fabricating success."""
    target = (provider or "deterministic").strip().lower()
    t0 = time.perf_counter()
    if target == "deterministic":
        return {
            "provider": "deterministic",
            "reachable": True,
            "configured": True,
            "models": ["creator-engine-rules-v1.2"],
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
            "error_class": None,
            "detail": "Deterministic rule engine active offline at PKR 0.",
        }

    if target == "ollama":
        base = _resolve_ollama_url()
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                r = await client.get(f"{base}/api/tags")
                r.raise_for_status()
                models = [m.get("name") for m in r.json().get("models", []) if m.get("name")]
                return {
                    "provider": "ollama",
                    "reachable": len(models) > 0,
                    "configured": True,
                    "models": models,
                    "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                    "error_class": None if models else "UNCONFIGURED",
                    "detail": f"Connected to {base}; {len(models)} local model(s) ready." if models else f"Ollama reachable at {base}, but no models pulled yet.",
                }
        except Exception as exc:
            from engines.security.guards import redact_secrets

            return {
                "provider": "ollama",
                "reachable": False,
                "configured": True,
                "models": [],
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "error_class": classify_provider_error(exc),
                "detail": f"Ollama offline at {base}: {redact_secrets(exc)}",
            }

    if target == "byok":
        base, model, key = _resolve_byok()
        if not _is_valid_secret(key):
            return {
                "provider": "byok",
                "reachable": False,
                "configured": False,
                "models": [],
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "error_class": "UNCONFIGURED",
                "detail": "OpenAI-compatible API key is unconfigured.",
            }
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                r = await client.get(f"{base}/models", headers={"Authorization": f"Bearer {key}"})
                r.raise_for_status()
                models = [m.get("id") for m in r.json().get("data", []) if m.get("id")][:25]
                return {
                    "provider": "byok",
                    "reachable": True,
                    "configured": True,
                    "models": models or [model],
                    "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                    "error_class": None,
                    "detail": f"Verified endpoint {base}.",
                }
        except Exception as exc:
            from engines.security.guards import redact_secrets

            return {
                "provider": "byok",
                "reachable": False,
                "configured": True,
                "models": [],
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "error_class": classify_provider_error(exc),
                "detail": f"Endpoint check failed ({base}): {redact_secrets(exc)}",
            }

    if target == "gemini":
        model, key = _resolve_gemini()
        if not _is_valid_secret(key):
            return {
                "provider": "gemini",
                "reachable": False,
                "configured": False,
                "models": [],
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "error_class": "UNCONFIGURED",
                "detail": "GEMINI_API_KEY is unconfigured.",
            }
        try:
            async with httpx.AsyncClient(timeout=timeout_seconds) as client:
                r = await client.get(
                    "https://generativelanguage.googleapis.com/v1beta/models",
                    headers={"x-goog-api-key": key},
                )
                r.raise_for_status()
                models = [str(m.get("name", "")).replace("models/", "") for m in r.json().get("models", []) if m.get("name")][:25]
                return {
                    "provider": "gemini",
                    "reachable": True,
                    "configured": True,
                    "models": models or [model],
                    "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                    "error_class": None,
                    "detail": f"Verified Google Gemini API ({len(models)} models listed).",
                }
        except Exception as exc:
            from engines.security.guards import redact_secrets

            return {
                "provider": "gemini",
                "reachable": False,
                "configured": True,
                "models": [],
                "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
                "error_class": classify_provider_error(exc),
                "detail": f"Gemini probe failed: {redact_secrets(exc)}",
            }

    if target in ("groq", "openrouter", "huggingface", "auto", "vault"):
        reg = _vault_reg()
        probe_id = None
        if target in ("auto", "vault"):
            for cand in reg.get_settings().get("ai_fallback_order", []):
                if not reg.is_disabled(cand) and (cand == "ollama" or reg.get_secret(cand)):
                    probe_id = cand
                    break
            probe_id = probe_id or "ollama"
        else:
            probe_id = target
        res = await reg.test_provider(probe_id)
        models = [m.get("id") for m in res.get("discovered_models", []) if m.get("id")]
        return {
            "provider": probe_id,
            "reachable": res.get("status") == "connected",
            "configured": bool(res.get("configured", False)),
            "models": models[:25],
            "latency_ms": res.get("latency_ms") or round((time.perf_counter() - t0) * 1000.0, 2),
            "error_class": None if res.get("status") == "connected" else ("UNCONFIGURED" if not res.get("configured") else "PROVIDER_ERROR"),
            "detail": str(res.get("error") or f"Status: {res.get('status')}"),
        }

    raise ValueError(f"Unsupported provider '{provider}'.")


async def generate_creative_brief(
    product_name: str,
    target_audience: str,
    goal: str,
    brand_name: str = "Creator Brand",
    mode: str = "deterministic",
    allow_deterministic_fallback: bool = True,
) -> Dict[str, Any]:
    """Generate a structured creative brief ready for Campaign Factory and Workflow DAG."""
    res = await generate_structured_copy(
        topic=f"{product_name} Brief for {target_audience}",
        objective=goal,
        doc_type="ad_copy",
        brand_name=brand_name,
        cta="Launch Campaign",
        mode=mode,
        allow_deterministic_fallback=allow_deterministic_fallback,
    )
    return {
        "campaign_name": f"{brand_name} — {product_name}"[:80],
        "offer": res["title"],
        "objective": goal,
        "audience": target_audience,
        "key_messages": res["hooks"],
        "recommended_channels": ["instagram_feed", "tiktok", "linkedin"],
        "generation_mode": res["generation_mode"],
        "ai_generated": res["ai_generated"],
        "fallback_used": res["fallback_used"],
        "latency_ms": res["latency_ms"],
    }


async def generate_brand_voice(
    brand_name: str,
    industry: str,
    target_audience: str,
    mode: str = "deterministic",
    allow_deterministic_fallback: bool = True,
) -> Dict[str, Any]:
    """Generate structured BrandDNA voice guidance (rules + tone descriptors)."""
    res = await generate_structured_copy(
        topic=f"{brand_name} Brand Voice ({industry})",
        objective=f"Resonate clearly with {target_audience}",
        doc_type="social_caption",
        brand_name=brand_name,
        tone="confident",
        cta="Explore Standard",
        mode=mode,
        allow_deterministic_fallback=allow_deterministic_fallback,
    )
    return {
        "voice_tone": "confident" if res["ai_generated"] else "authoritative",
        "voice_principles": res["hooks"],
        "sample_tagline": res["body"],
        "suggested_restricted_words": ["cheap", "guaranteed miracle", "free forever"],
        "generation_mode": res["generation_mode"],
        "ai_generated": res["ai_generated"],
        "fallback_used": res["fallback_used"],
        "latency_ms": res["latency_ms"],
    }


async def stream_structured_copy(
    topic: str,
    objective: str,
    doc_type: str = "social_caption",
    brand_name: str = "Creator Brand",
    tone: str = "authoritative",
    cta: str = "Learn More",
    language: str = "en",
    mode: str = "deterministic",
    model_override: Optional[str] = None,
    allow_deterministic_fallback: bool = False,
) -> AsyncIterator[Dict[str, Any]]:
    """
    Yield streaming copy generation chunks over async iterator (cancellable via task cancellation).
    Uses native provider streaming for Ollama/OpenAI-compatible when configured, or deterministic chunking.
    """
    fallback_flag = False
    req_mode = (mode or "deterministic").strip().lower()
    if req_mode in ("auto", "groq", "gemini", "openrouter", "huggingface"):
        try:
            reg = _vault_reg()
            prompt = (
                f"Write concise {tone} {doc_type} copy for {brand_name} in {language} about {topic}. "
                f"Objective: {objective}. CTA: {cta}."
            )
            full_text = ""
            final_meta: Dict[str, Any] = {}
            async for ev in reg.stream_live(
                prompt=prompt,
                system_prompt="You are a precision marketing copywriter. Respond cleanly with ready-to-publish copy.",
                provider_id=None if req_mode == "auto" else req_mode,
                model=model_override,
            ):
                if ev.get("event") == "chunk":
                    delta = str(ev.get("delta") or "")
                    full_text += delta
                    yield {
                        "event": "chunk",
                        "delta": delta,
                        "ai_generated": True,
                        "generation_mode": f"{ev.get('provider')}:{ev.get('model')}",
                    }
                elif ev.get("event") == "done":
                    final_meta = ev
            if full_text:
                yield {
                    "event": "done",
                    "body": final_meta.get("text") or full_text,
                    "ai_generated": True,
                    "generation_mode": f"{final_meta.get('provider', req_mode)}:{final_meta.get('model', model_override or 'live')}",
                    "provider": final_meta.get("provider"),
                    "model": final_meta.get("model"),
                    "fallback_used": False,
                }
                return
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            if not allow_deterministic_fallback:
                raise AIProviderUnavailableError(str(exc), error_class="UNCONFIGURED") from exc
            fallback_flag = True
            req_mode = "deterministic"

    if req_mode == "ollama":
        status = await get_ai_provider_status()
        if not status["ollama_local"]["available"]:
            if not allow_deterministic_fallback:
                raise AIProviderUnavailableError("Local Ollama is offline.", error_class="UNCONFIGURED")
            req_mode = "deterministic"
            fallback_flag = True
        else:
            fallback_flag = False
            ollama_url = status["ollama_local"]["base_url"]
            model = model_override or status["ollama_local"]["models"][0]
            prompt = f"Write concise {tone} {doc_type} copy for {brand_name} about {topic}. Objective: {objective}. CTA: {cta}."
            async with httpx.AsyncClient(timeout=float(_RUNTIME_CONFIG["default_timeout_seconds"])) as client:
                async with client.stream(
                    "POST",
                    f"{ollama_url}/api/generate",
                    json={"model": model, "prompt": prompt, "stream": True},
                ) as resp:
                    resp.raise_for_status()
                    full_text = ""
                    async for line in resp.aiter_lines():
                        if not line:
                            continue
                        obj = json.loads(line)
                        delta = obj.get("response", "")
                        if delta:
                            full_text += delta
                            yield {"event": "chunk", "delta": delta, "ai_generated": True, "generation_mode": f"ollama:{model}"}
                        if obj.get("done"):
                            yield {"event": "done", "body": full_text, "ai_generated": True, "generation_mode": f"ollama:{model}", "fallback_used": False}
                            return
            return

    res = await generate_structured_copy(
        topic=topic,
        objective=objective,
        doc_type=doc_type,
        brand_name=brand_name,
        tone=tone,
        cta=cta,
        language=language,
        mode=req_mode,
        model_override=model_override,
        allow_deterministic_fallback=allow_deterministic_fallback,
    )
    words = res["body"].split(" ")
    for i, w in enumerate(words):
        prefix = "" if i == 0 else " "
        yield {
            "event": "chunk",
            "delta": prefix + w,
            "ai_generated": res["ai_generated"],
            "generation_mode": res["generation_mode"],
        }
        await asyncio.sleep(0.01)
    yield {"event": "done", **res, "fallback_used": res["fallback_used"] or fallback_flag}

