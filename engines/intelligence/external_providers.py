"""
Creator Engine — Unified External Provider Registry (`engines.intelligence.external_providers`)
Manages live provider discovery, verified free-tier capability filtering, encrypted vault
credentials, quota telemetry, Offline Mode, Free-Only Mode, and real AI generation.

Strict guarantees:
- NO outdated hardcoded AI model presets — models are discovered LIVE from each provider.
- Verified free-tier filtering (e.g., OpenRouter exact prompt=0 & completion=0 pricing check).
- Pexels remains explicitly DISABLED until API access is confirmed.
- Ollama remains optional and gracefully reports offline status without blocking the app.
- Zero simulated AI outputs.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import shutil
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Dict, List, Optional, Tuple

import httpx

from engines.intelligence.context_validation.windowing import context_window_manager
from engines.intelligence.vault import CredentialVault, credential_vault, mask_secret

logger = logging.getLogger("creatorengine.providers")

RETRYABLE_STATUS_CODES = {429, 502, 503, 504}


def classify_external_error(
    exc: Optional[Exception] = None,
    status_code: Optional[int] = None,
) -> Tuple[str, str]:
    """Map HTTP status codes and transport exceptions into structured diagnostic codes."""
    if isinstance(exc, asyncio.CancelledError):
        return ("CANCELLED", "Request was cancelled cleanly.")
    if status_code in (401, 403):
        return ("UNAUTHORIZED", "Verify or replace the API key in Providers & Vault.")
    if status_code == 402:
        return ("QUOTA_EXCEEDED", "Provider credit balance or character quota exhausted.")
    if status_code == 429:
        return ("RATE_LIMITED", "Rate limit reached; wait briefly or switch Free-Only fallback order.")
    if status_code in (500, 502, 503, 504):
        return ("UPSTREAM_UNAVAILABLE", "Upstream service temporarily unavailable after bounded retries.")
    if isinstance(exc, httpx.TimeoutException):
        return ("TIMEOUT", "Upstream request timed out; retry or choose a lower-latency model.")
    if isinstance(exc, (httpx.ConnectError, httpx.NetworkError)):
        return ("CONNECTION_ERROR", "Cannot reach endpoint; verify internet connectivity or enable Offline Mode.")
    return ("PROVIDER_ERROR", "Check provider credentials, endpoint availability, and request parameters.")


class ActiveRequestRegistry:
    """Thread-safe cancellation ledger for in-flight provider/AI HTTP calls with user/workspace ownership."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._events: Dict[str, asyncio.Event] = {}
        self._tasks: Dict[str, Optional[asyncio.Task[Any]]] = {}
        self._owners: Dict[str, Tuple[Optional[str], Optional[str]]] = {}

    def register(
        self,
        request_id: Optional[str] = None,
        task: Optional[asyncio.Task[Any]] = None,
        *,
        user_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Tuple[str, asyncio.Event]:
        rid = (request_id or f"req_{uuid.uuid4().hex[:12]}").strip()
        with self._lock:
            ev = self._events.get(rid) or asyncio.Event()
            self._events[rid] = ev
            if task is not None or rid not in self._tasks:
                self._tasks[rid] = task
            if rid not in self._owners or user_id is not None or workspace_id is not None:
                self._owners[rid] = (user_id, workspace_id)
        return rid, ev

    def cancel(self, request_id: str, *, user_id: Optional[str] = None, workspace_id: Optional[str] = None) -> bool:
        with self._lock:
            ev = self._events.get(request_id)
            if ev is None:
                return False
            owner_uid, owner_ws = self._owners.get(request_id, (None, None))
            if user_id is not None and owner_uid is not None and owner_uid != user_id:
                raise PermissionError("Cannot cancel another user's active request.")
            if workspace_id is not None and owner_ws is not None and owner_ws != workspace_id:
                raise PermissionError("Cannot cancel an active request in another workspace.")
            task = self._tasks.get(request_id)
            ev.set()
            if task is not None and not task.done():
                task.cancel()
            return True

    def unregister(self, request_id: str) -> None:
        with self._lock:
            self._events.pop(request_id, None)
            self._tasks.pop(request_id, None)
            self._owners.pop(request_id, None)

    def active_ids(self, *, user_id: Optional[str] = None, workspace_id: Optional[str] = None) -> List[str]:
        with self._lock:
            out: List[str] = []
            for rid in self._events.keys():
                owner_uid, owner_ws = self._owners.get(rid, (None, None))
                if user_id is not None and owner_uid is not None and owner_uid != user_id:
                    continue
                if workspace_id is not None and owner_ws is not None and owner_ws != workspace_id:
                    continue
                out.append(rid)
            return out


active_request_registry = ActiveRequestRegistry()


async def request_with_bounded_retry(
    client: httpx.AsyncClient,
    method: str,
    url: str,
    *,
    cancel_event: Optional[asyncio.Event] = None,
    max_retries: int = 2,
    base_backoff: float = 0.35,
    **kwargs: Any,
) -> Tuple[httpx.Response, int]:
    """
    Execute an HTTP request with bounded retries on transient errors (429/502/503/504 & timeouts).
    Checks cancellation signals before every attempt and abort-sleeps cleanly.
    """
    attempt = 0
    while True:
        if cancel_event is not None and cancel_event.is_set():
            raise asyncio.CancelledError("Request cancelled by operator.")
        try:
            resp = await client.request(method, url, **kwargs)
            if resp.status_code in RETRYABLE_STATUS_CODES and attempt < max_retries:
                delay = min(2.5, base_backoff * (2 ** attempt))
                retry_after = resp.headers.get("retry-after") or resp.headers.get("Retry-After")
                if retry_after:
                    try:
                        delay = min(2.5, max(0.1, float(retry_after)))
                    except ValueError:
                        pass
                attempt += 1
                if cancel_event is not None:
                    try:
                        await asyncio.wait_for(cancel_event.wait(), timeout=delay)
                        raise asyncio.CancelledError("Request cancelled during backoff.")
                    except asyncio.TimeoutError:
                        pass
                else:
                    await asyncio.sleep(delay)
                continue
            return resp, attempt
        except asyncio.CancelledError:
            raise
        except (httpx.TimeoutException, httpx.ConnectError, httpx.NetworkError):
            if attempt >= max_retries:
                raise
            delay = min(2.0, base_backoff * (2 ** attempt))
            attempt += 1
            if cancel_event is not None:
                try:
                    await asyncio.wait_for(cancel_event.wait(), timeout=delay)
                    raise asyncio.CancelledError("Request cancelled during backoff.")
                except asyncio.TimeoutError:
                    pass
            else:
                await asyncio.sleep(delay)


@dataclass(frozen=True)
class ProviderDefinition:
    id: str
    name: str
    category: str  # "ai" | "voice" | "media" | "icons" | "animation" | "typography"
    description: str
    license: str
    license_url: str
    env_var: Optional[str] = None
    requires_key: bool = False
    local: bool = False
    optional: bool = False
    free_tier: bool = True
    default_disabled: bool = False
    disabled_reason: Optional[str] = None
    base_url: str = ""
    docs_url: str = ""
    capabilities: List[str] = field(default_factory=list)
    commercial_use: bool = True
    attribution_required: bool = False
    key_placeholder: str = ""


PROVIDER_DEFINITIONS: Dict[str, ProviderDefinition] = {
    "ollama": ProviderDefinition(
        id="ollama",
        name="Ollama (Local AI)",
        category="ai",
        description="Optional on-device LLM inference at http://127.0.0.1:11434. Models discovered live via /api/tags.",
        license="MIT License",
        license_url="https://github.com/ollama/ollama/blob/main/LICENSE",
        env_var="OLLAMA_BASE_URL",
        requires_key=False,
        local=True,
        optional=True,
        free_tier=True,
        base_url="http://127.0.0.1:11434",
        docs_url="https://ollama.com/library",
        capabilities=["text_generation", "live_model_discovery", "offline", "json_mode"],
        commercial_use=True,
        attribution_required=False,
    ),
    "gemini": ProviderDefinition(
        id="gemini",
        name="Google Gemini",
        category="ai",
        description="Multimodal reasoning & structured generation. Models discovered live from /v1beta/models.",
        license="Google Gemini API Terms",
        license_url="https://ai.google.dev/gemini-api/terms",
        env_var="GEMINI_API_KEY",
        requires_key=True,
        free_tier=True,
        base_url="https://generativelanguage.googleapis.com/v1beta",
        docs_url="https://aistudio.google.com/apikey",
        capabilities=["text_generation", "live_model_discovery", "json_mode"],
        commercial_use=True,
        attribution_required=False,
        key_placeholder="AIza...",
    ),
    "groq": ProviderDefinition(
        id="groq",
        name="Groq",
        category="ai",
        description="Low-latency OpenAI-compatible inference. Models and rate limits discovered live.",
        license="Groq Terms of Service",
        license_url="https://groq.com/terms-of-use/",
        env_var="GROQ_API_KEY",
        requires_key=True,
        free_tier=True,
        base_url="https://api.groq.com/openai/v1",
        docs_url="https://console.groq.com/keys",
        capabilities=["text_generation", "live_model_discovery", "quota_telemetry"],
        commercial_use=True,
        attribution_required=False,
        key_placeholder="gsk_...",
    ),
    "openrouter": ProviderDefinition(
        id="openrouter",
        name="OpenRouter",
        category="ai",
        description="Multi-model router with live pricing inspection — Free-Only mode restricts strictly to verified $0 prompt/$0 completion models.",
        license="OpenRouter Terms",
        license_url="https://openrouter.ai/terms",
        env_var="OPENROUTER_API_KEY",
        requires_key=True,
        free_tier=True,
        base_url="https://openrouter.ai/api/v1",
        docs_url="https://openrouter.ai/keys",
        capabilities=["text_generation", "live_model_discovery", "verified_free_filter", "quota_telemetry"],
        commercial_use=True,
        attribution_required=False,
        key_placeholder="sk-or-v1-...",
    ),
    "huggingface": ProviderDefinition(
        id="huggingface",
        name="Hugging Face",
        category="ai",
        description="Open-weights inference & live model discovery via Hugging Face Hub / Router API.",
        license="Model-specific (Apache 2.0 / MIT / Llama)",
        license_url="https://huggingface.co/terms-of-service",
        env_var="HUGGINGFACE_API_KEY",
        requires_key=True,
        free_tier=True,
        base_url="https://router.huggingface.co",
        docs_url="https://huggingface.co/settings/tokens",
        capabilities=["text_generation", "live_model_discovery"],
        commercial_use=True,
        attribution_required=False,
        key_placeholder="hf_...",
    ),
    "elevenlabs": ProviderDefinition(
        id="elevenlabs",
        name="ElevenLabs",
        category="voice",
        description="Voice synthesis & character-quota telemetry. Models discovered live via /v1/models.",
        license="ElevenLabs Terms (commercial rights depend on tier)",
        license_url="https://elevenlabs.io/terms-of-use",
        env_var="ELEVENLABS_API_KEY",
        requires_key=True,
        free_tier=True,
        base_url="https://api.elevenlabs.io/v1",
        docs_url="https://elevenlabs.io/app/settings/api-keys",
        capabilities=["tts", "live_model_discovery", "quota_telemetry"],
        commercial_use=False,
        attribution_required=True,
        key_placeholder="sk_...",
    ),
    "openverse": ProviderDefinition(
        id="openverse",
        name="Openverse",
        category="media",
        description="Openly licensed CC0 & Creative Commons image/audio discovery. No API key required.",
        license="CC0 / CC-BY / CC-BY-SA (per asset)",
        license_url="https://openverse.org/about",
        requires_key=False,
        free_tier=True,
        base_url="https://api.openverse.org/v1",
        docs_url="https://api.openverse.org/v1/",
        capabilities=["image_search", "audio_search", "commercial_filter"],
        commercial_use=True,
        attribution_required=True,
    ),
    "unsplash": ProviderDefinition(
        id="unsplash",
        name="Unsplash",
        category="media",
        description="Editorial stock photography with mandatory photographer attribution & download-event tracking.",
        license="Unsplash License",
        license_url="https://unsplash.com/license",
        env_var="UNSPLASH_ACCESS_KEY",
        requires_key=True,
        free_tier=True,
        base_url="https://api.unsplash.com",
        docs_url="https://unsplash.com/oauth/applications",
        capabilities=["image_search", "attribution", "download_tracking", "quota_telemetry"],
        commercial_use=True,
        attribution_required=True,
        key_placeholder="Unsplash Access Key",
    ),
    "pixabay": ProviderDefinition(
        id="pixabay",
        name="Pixabay",
        category="media",
        description="Royalty-free stock photos & videos with 24-hour local response caching per Pixabay API terms.",
        license="Pixabay Content License",
        license_url="https://pixabay.com/service/license-summary/",
        env_var="PIXABAY_API_KEY",
        requires_key=True,
        free_tier=True,
        base_url="https://pixabay.com/api",
        docs_url="https://pixabay.com/api/docs/",
        capabilities=["image_search", "video_search", "24h_cache", "quota_telemetry"],
        commercial_use=True,
        attribution_required=False,
        key_placeholder="Pixabay API Key",
    ),
    "pexels": ProviderDefinition(
        id="pexels",
        name="Pexels",
        category="media",
        description="Stock photo/video provider — explicitly disabled until API access becomes available.",
        license="Pexels License",
        license_url="https://www.pexels.com/license/",
        env_var="PEXELS_API_KEY",
        requires_key=True,
        default_disabled=True,
        disabled_reason="Kept disabled until Pexels API access becomes available.",
        base_url="https://api.pexels.com",
        docs_url="https://www.pexels.com/api/",
        capabilities=["image_search", "video_search"],
        commercial_use=True,
        attribution_required=False,
    ),
    "iconify": ProviderDefinition(
        id="iconify",
        name="Iconify",
        category="icons",
        description="Searchable editable vector icons with bundled offline Lucide collection and live API search.",
        license="MIT (framework) / ISC (Lucide offline set)",
        license_url="https://github.com/iconify/iconify/blob/main/license.txt",
        requires_key=False,
        local=True,
        free_tier=True,
        base_url="https://api.iconify.design",
        docs_url="https://iconify.design/docs/api/",
        capabilities=["icon_search", "svg_export", "offline"],
        commercial_use=True,
        attribution_required=False,
    ),
    "dotlottie": ProviderDefinition(
        id="dotlottie",
        name="dotLottie",
        category="animation",
        description="Motion graphics playback & local .lottie/.json import via @lottiefiles/dotlottie-react.",
        license="MIT License",
        license_url="https://github.com/LottieFiles/dotlottie-web/blob/main/LICENSE",
        requires_key=False,
        local=True,
        free_tier=True,
        docs_url="https://developers.lottiefiles.com/docs/dotlottie-player/",
        capabilities=["animation_playback", "local_import", "offline"],
        commercial_use=True,
        attribution_required=False,
    ),
    "google_fonts": ProviderDefinition(
        id="google_fonts",
        name="Google Fonts / TypeVault",
        category="typography",
        description="Curated 65-family on-demand offline typography library from google/fonts with preserved licenses + optional Google Fonts API sync.",
        license="SIL OFL 1.1 / Apache 2.0 / UFL",
        license_url="https://github.com/google/fonts",
        env_var="GOOGLE_FONTS_API_KEY",
        requires_key=False,
        local=True,
        free_tier=True,
        base_url="https://www.googleapis.com/webfonts/v1/webfonts",
        docs_url="https://developers.google.com/fonts/docs/developer_api",
        capabilities=["font_catalog", "on_demand_offline", "license_preservation", "variable_axes"],
        commercial_use=True,
        attribution_required=False,
        key_placeholder="AIza... (optional for live directory sync)",
    ),
}

AI_PROVIDER_ORDER = ["ollama", "groq", "gemini", "openrouter", "huggingface"]


def infer_model_capabilities(provider_id: str, raw_meta: Dict[str, Any]) -> List[str]:
    """Detect verified model capabilities strictly from live provider metadata."""
    explicit = raw_meta.get("capabilities")
    if isinstance(explicit, list) and explicit:
        return [str(c) for c in explicit]

    mid = str(raw_meta.get("id") or "").lower()
    ctx = int(raw_meta.get("context_length") or 0)
    caps: List[str] = []

    if provider_id == "elevenlabs":
        caps.append("tts")
        if raw_meta.get("can_do_text_to_speech", True):
            caps.append("voice_synthesis")
        return caps

    caps.extend(["text", "streaming"])

    if provider_id == "openrouter":
        arch = raw_meta.get("architecture") or {}
        in_mods = arch.get("input_modalities") or []
        modality = str(arch.get("modality") or "").lower()
        if "image" in in_mods or "image" in modality:
            caps.append("vision")
        params = raw_meta.get("supported_parameters") or []
        if "response_format" in params or "structured_outputs" in params:
            caps.append("json_mode")
        if "reasoning" in params or "include_reasoning" in params:
            caps.append("reasoning")
    elif provider_id == "gemini":
        methods = raw_meta.get("supportedGenerationMethods") or []
        if "generateContent" in methods or not methods:
            caps.append("json_mode")
        if any(tok in mid for tok in ("1.5", "2.0", "2.5", "flash", "pro", "vision")):
            caps.append("vision")
        if "2.5" in mid or "thinking" in mid:
            caps.append("reasoning")
    elif provider_id == "groq":
        caps.append("json_mode")
        if any(tok in mid for tok in ("vision", "llama-4", "scout", "maverick")):
            caps.append("vision")
        if any(tok in mid for tok in ("r1", "qwq", "reasoning")):
            caps.append("reasoning")
    elif provider_id == "huggingface":
        tag = str(raw_meta.get("pipeline_tag") or "").lower()
        tags = [str(t).lower() for t in (raw_meta.get("tags") or [])]
        if tag == "image-text-to-text" or "vision" in tags:
            caps.append("vision")
    elif provider_id == "ollama":
        caps.extend(["local", "offline", "json_mode"])
        families = [str(f).lower() for f in (raw_meta.get("families") or [])]
        if any(tok in mid for tok in ("vision", "llava", "-vl")) or "clip" in families:
            caps.append("vision")
        if any(tok in mid for tok in ("r1", "qwq", "deepseek-r1")):
            caps.append("reasoning")

    if ctx >= 64000:
        caps.append("long_context")

    # Preserve deterministic order without duplicates
    seen = set()
    return [c for c in caps if not (c in seen or seen.add(c))]


def filter_verified_free_models(provider_id: str, raw_models: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Strictly annotate and filter discovered models using live provider metadata.
    Never guesses free-tier status for unverified models when pricing metadata exists.
    """
    out: List[Dict[str, Any]] = []
    for m in raw_models:
        mid = str(m.get("id") or "").strip()
        if not mid:
            continue
        if provider_id == "openrouter":
            pricing = m.get("pricing") or {}
            prompt_cost = str(pricing.get("prompt", "")).strip()
            comp_cost = str(pricing.get("completion", "")).strip()
            is_free = prompt_cost in ("0", "0.0", "0.00") and comp_cost in ("0", "0.0", "0.00")
            free_label = "Verified $0/$0" if is_free else "Paid/Metered"
        elif provider_id == "ollama":
            is_free = True
            free_label = "Local Free"
        elif provider_id == "groq":
            is_free = True
            free_label = "Rate-Limited Free Tier"
        elif provider_id == "gemini":
            is_free = True
            free_label = "AI Studio Free/Metered Tier"
        elif provider_id == "huggingface":
            is_free = bool(m.get("is_free", True))
            free_label = "HF Inference Tier"
        else:
            is_free = bool(m.get("is_free", False))
            free_label = m.get("pricing_label") or "Provider Tier"

        out.append({
            "id": mid,
            "name": m.get("name") or mid,
            "is_free": is_free,
            "pricing_label": free_label,
            "context_length": m.get("context_length"),
            "size_mb": m.get("size_mb"),
            "capabilities": infer_model_capabilities(provider_id, m),
        })
    return out


class ExternalProviderRegistry:
    """Central live-discovery provider registry for Creator Engine."""

    def __init__(self, vault: Optional[CredentialVault] = None, timeout: float = 20.0):
        self.vault = vault or credential_vault
        self.timeout = timeout
        self._last_probe: Dict[str, Dict[str, Any]] = {}
        self._ws_probes: Dict[Tuple[str, str], Dict[str, Any]] = {}

    def _get_probe(self, provider_id: str, workspace_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        if workspace_id:
            return self._ws_probes.get((workspace_id, provider_id))
        return self._last_probe.get(provider_id)

    def _set_probe(self, provider_id: str, probe: Dict[str, Any], workspace_id: Optional[str] = None) -> None:
        if workspace_id:
            self._ws_probes[(workspace_id, provider_id)] = probe
        else:
            self._last_probe[provider_id] = probe

    def clear_probe(self, provider_id: str, workspace_id: Optional[str] = None) -> None:
        if workspace_id:
            self._ws_probes.pop((workspace_id, provider_id), None)
        else:
            self._last_probe.pop(provider_id, None)

    def get_ollama_url(self, workspace_id: Optional[str] = None) -> str:
        from engines.security.guards import validate_public_http_url

        cfg_url = str(self.get_settings(workspace_id).get("ollama_base_url") or "").strip()
        raw = (cfg_url or os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")).rstrip("/")
        return validate_public_http_url(raw, allow_localhost=True, resolve_dns=False)

    def get_secret(self, provider_id: str, workspace_id: Optional[str] = None) -> Optional[str]:
        spec = PROVIDER_DEFINITIONS.get(provider_id)
        if not spec or not spec.env_var or provider_id == "ollama":
            return None
        return self.vault.get_secret(spec.env_var, provider_id=provider_id, workspace_id=workspace_id)

    def get_settings(self, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        return self.vault.get_settings(workspace_id=workspace_id)

    def is_disabled(self, provider_id: str, workspace_id: Optional[str] = None) -> bool:
        spec = PROVIDER_DEFINITIONS.get(provider_id)
        if not spec or provider_id == "pexels":
            return True
        settings = self.get_settings(workspace_id)
        if provider_id in settings.get("disabled_providers", []):
            return True
        if settings.get("offline_mode") and not spec.local:
            return True
        if settings.get("local_only_mode") and not spec.local:
            return True
        return False

    def _check_quota_available(self, provider_id: str, workspace_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Enforce optional configured daily request caps without silently switching to paid tiers."""
        settings = self.get_settings(workspace_id)
        limits = settings.get("quota_limits") or {}
        raw_cap = limits.get(provider_id)
        if raw_cap is None:
            return None
        cap = int(raw_cap)
        if cap <= 0:
            return None
        today = time.strftime("%Y-%m-%d", time.gmtime())
        telem = self.vault.get_telemetry(workspace_id=workspace_id).get(provider_id, {})
        used = int(telem.get("daily_requests", 0)) if telem.get("daily_date") == today else 0
        if used >= cap:
            return {
                "error_class": "QUOTA_EXCEEDED",
                "error": f"Daily quota limit ({used}/{cap}) reached for '{provider_id}'.",
            }
        return None

    def get_selected_model(self, provider_id: str, workspace_id: Optional[str] = None) -> Optional[str]:
        return self.get_settings(workspace_id).get("selected_models", {}).get(provider_id)

    def _serialize(
        self,
        spec: ProviderDefinition,
        probe: Optional[Dict[str, Any]] = None,
        *,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        settings = self.get_settings(workspace_id)
        free_only = bool(settings.get("free_only_mode", True))
        secret = self.get_secret(spec.id, workspace_id=workspace_id)
        source = (
            self.vault.get_secret_source(spec.env_var, spec.id, workspace_id=workspace_id)
            if spec.env_var and spec.id != "ollama"
            else None
        )
        configured = bool(secret) if spec.requires_key else True
        policy_disabled = spec.id == "pexels" or spec.id in settings.get("disabled_providers", [])
        offline_blocked = bool(settings.get("offline_mode") and not spec.local)
        local_only_blocked = bool(settings.get("local_only_mode") and not spec.local)

        if policy_disabled:
            status = "disabled"
        elif offline_blocked:
            status = "offline_blocked"
        elif local_only_blocked:
            status = "local_only_blocked"
        elif probe and probe.get("status"):
            status = probe["status"]
        elif spec.requires_key and not configured:
            status = "not_configured"
        elif spec.id in ("openverse", "iconify", "dotlottie", "google_fonts"):
            status = "ready"
        elif spec.id == "ollama":
            status = "offline"
        else:
            status = "configured" if configured else "not_configured"

        all_models: List[Dict[str, Any]] = list(probe.get("discovered_models", [])) if probe else []
        visible_models = [m for m in all_models if m.get("is_free")] if free_only else all_models
        agg_caps: List[str] = []
        for m in visible_models:
            for cap in m.get("capabilities", []):
                if cap not in agg_caps:
                    agg_caps.append(cap)
        telemetry = self.vault.get_telemetry(workspace_id=workspace_id).get(spec.id)
        quota = (probe.get("quota") if probe else None) or (telemetry.get("last_quota") if telemetry else None)
        quota_limit = (settings.get("quota_limits") or {}).get(spec.id)

        disabled_reason: Optional[str] = None
        if policy_disabled:
            disabled_reason = spec.disabled_reason
        elif offline_blocked:
            disabled_reason = "Paused while Offline Mode is enabled."
        elif local_only_blocked:
            disabled_reason = "Paused while Local-Only Mode is enabled."

        return {
            "id": spec.id,
            "name": spec.name,
            "category": spec.category,
            "description": spec.description,
            "license": spec.license,
            "license_url": spec.license_url,
            "env_var": spec.env_var,
            "requires_key": spec.requires_key,
            "configured": configured,
            "secret_source": source,
            "secret_preview": mask_secret(secret) if secret else "",
            "local": spec.local,
            "optional": spec.optional,
            "free_tier": spec.free_tier,
            "disabled": policy_disabled or offline_blocked or local_only_blocked,
            "policy_disabled": policy_disabled,
            "local_only_blocked": local_only_blocked,
            "disabled_reason": disabled_reason,
            "status": status,
            "docs_url": spec.docs_url,
            "base_url": self.get_ollama_url(workspace_id) if spec.id == "ollama" else spec.base_url,
            "selected_model": self.get_selected_model(spec.id, workspace_id),
            "discovered_models": visible_models,
            "total_discovered_models": len(all_models),
            "free_only_filtered": free_only,
            "capabilities": list(spec.capabilities),
            "model_capabilities": agg_caps,
            "commercial_use": spec.commercial_use,
            "attribution_required": spec.attribution_required,
            "key_placeholder": spec.key_placeholder,
            "latency_ms": probe.get("latency_ms") if probe else None,
            "error": probe.get("error") if probe else None,
            "error_class": probe.get("error_class") if probe else None,
            "recommendation": probe.get("recommendation") if probe else None,
            "quota": quota,
            "quota_limit": quota_limit,
            "telemetry": telemetry,
            "checked_at": probe.get("checked_at") if probe else None,
        }

    async def list_providers(self, probe_ollama: bool = True, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        if probe_ollama:
            await self.probe_ollama(workspace_id=workspace_id)
        return {
            "providers": [
                self._serialize(spec, self._get_probe(spec.id, workspace_id), workspace_id=workspace_id)
                for spec in PROVIDER_DEFINITIONS.values()
            ],
            "settings": self.get_settings(workspace_id),
        }

    async def probe_ollama(self, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        base = self.get_ollama_url(workspace_id)
        t0 = time.perf_counter()
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                res = await client.get(f"{base}/api/tags")
                latency_ms = round((time.perf_counter() - t0) * 1000, 1)
                if res.status_code == 200:
                    raw = res.json().get("models", [])
                    models = filter_verified_free_models(
                        "ollama",
                        [
                            {
                                "id": m.get("name"),
                                "name": m.get("name"),
                                "size_mb": round(int(m.get("size", 0) or 0) / (1024 * 1024), 1),
                            }
                            for m in raw
                            if m.get("name")
                        ],
                    )
                    total_mb = round(sum(m.get("size_mb") or 0 for m in models), 1)
                    probe = {
                        "status": "connected" if models else "ready_no_models",
                        "latency_ms": latency_ms,
                        "discovered_models": models,
                        "quota": {
                            "label": "Local Disk",
                            "used": f"{total_mb} MB",
                            "limit": f"{len(models)} installed model(s)",
                            "cost": "$0.00",
                        },
                        "error": None if models else "Ollama is online, but no models are installed yet.",
                        "checked_at": now,
                    }
                    self._set_probe("ollama", probe, workspace_id)
                    return probe
                probe = {"status": "error", "latency_ms": latency_ms, "discovered_models": [], "error": f"Ollama HTTP {res.status_code}", "checked_at": now}
        except Exception:
            probe = {
                "status": "offline",
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                "discovered_models": [],
                "error": f"Optional local Ollama server not detected at {base}.",
                "checked_at": now,
            }
        self._set_probe("ollama", probe, workspace_id)
        return probe

    async def test_provider(
        self,
        provider_id: str,
        cancel_event: Optional[asyncio.Event] = None,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        spec = PROVIDER_DEFINITIONS.get(provider_id)
        if not spec:
            raise ValueError(f"Unknown provider '{provider_id}'.")
        now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        if provider_id == "pexels":
            probe = {
                "status": "disabled",
                "discovered_models": [],
                "error": spec.disabled_reason,
                "error_class": "POLICY_DISABLED",
                "recommendation": "Use Openverse, Unsplash, Pixabay, Iconify, or local CC0 Stock.",
                "checked_at": now,
            }
            self._set_probe(provider_id, probe, workspace_id)
            return self._serialize(spec, probe, workspace_id=workspace_id)

        if self.get_settings(workspace_id).get("offline_mode") and not spec.local:
            probe = {
                "status": "offline_blocked",
                "discovered_models": [],
                "error": "Offline Mode is active.",
                "error_class": "OFFLINE_BLOCKED",
                "recommendation": "Disable Offline Mode in Providers & Vault to allow remote API checks.",
                "checked_at": now,
            }
            self._set_probe(provider_id, probe, workspace_id)
            return self._serialize(spec, probe, workspace_id=workspace_id)

        if provider_id == "ollama":
            probe_res = await self.probe_ollama(workspace_id=workspace_id)
            self.vault.record_telemetry(
                "ollama",
                workspace_id=workspace_id,
                success=probe_res.get("status") in ("connected", "ready_no_models"),
                latency_ms=probe_res.get("latency_ms"),
                error_class=None if probe_res.get("status") in ("connected", "ready_no_models") else "CONNECTION_ERROR",
                quota=probe_res.get("quota"),
            )
            return self._serialize(spec, probe_res, workspace_id=workspace_id)

        if provider_id == "dotlottie":
            probe = {
                "status": "ready",
                "latency_ms": 0.1,
                "discovered_models": [],
                "quota": {"label": "Local Player", "used": "Ready", "limit": "MIT", "cost": "$0.00"},
                "error": None,
                "error_class": None,
                "recommendation": "Offline dotLottie player ready (@lottiefiles/dotlottie-react).",
                "checked_at": now,
            }
            self._set_probe(provider_id, probe, workspace_id)
            return self._serialize(spec, probe, workspace_id=workspace_id)

        secret = self.get_secret(provider_id, workspace_id=workspace_id)
        if spec.requires_key and not secret:
            probe = {
                "status": "not_configured",
                "discovered_models": [],
                "error": f"Configure {spec.env_var} in the encrypted local vault.",
                "error_class": "UNCONFIGURED",
                "recommendation": f"Add a valid key under {spec.env_var} to unlock {spec.name}.",
                "checked_at": now,
            }
            self._set_probe(provider_id, probe, workspace_id)
            return self._serialize(spec, probe, workspace_id=workspace_id)

        t0 = time.perf_counter()
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                if provider_id == "openverse":
                    r, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        "https://api.openverse.org/v1/images/",
                        cancel_event=cancel_event,
                        max_retries=1,
                        params={"q": "studio", "page_size": 1},
                        headers={"User-Agent": "CreatorEngine/1.0"},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r.status_code == 200:
                        probe = {"status": "connected", "latency_ms": lat, "discovered_models": [], "quota": {"label": "Anonymous Access", "used": f"{r.json().get('result_count', 0)} sample hits", "limit": "Rate-limited open API", "cost": "$0.00"}, "error": None, "checked_at": now}
                    else:
                        ec, rec = classify_external_error(status_code=r.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Openverse HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "iconify":
                    r, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        "https://api.iconify.design/search",
                        cancel_event=cancel_event,
                        max_retries=1,
                        params={"query": "play", "limit": 3},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r.status_code == 200:
                        probe = {"status": "connected", "latency_ms": lat, "discovered_models": [], "quota": {"label": "Icon API + Offline Lucide", "used": f"{r.json().get('total', 0)} matches", "limit": "Free / MIT", "cost": "$0.00"}, "error": None, "checked_at": now}
                    else:
                        ec, rec = classify_external_error(status_code=r.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Iconify HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "google_fonts":
                    if secret:
                        r, _ = await request_with_bounded_retry(
                            client,
                            "GET",
                            spec.base_url,
                            cancel_event=cancel_event,
                            max_retries=1,
                            params={"key": secret, "sort": "popularity"},
                        )
                        lat = round((time.perf_counter() - t0) * 1000, 1)
                        if r.status_code == 200:
                            cnt = len(r.json().get("items", []))
                            probe = {"status": "connected", "latency_ms": lat, "discovered_models": [], "quota": {"label": "Live API + TypeVault", "used": f"{cnt} families live", "limit": "Free API", "cost": "$0.00"}, "error": None, "checked_at": now}
                        else:
                            ec, rec = classify_external_error(status_code=r.status_code)
                            probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Google Fonts API HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}
                    else:
                        probe = {"status": "ready", "latency_ms": 0.2, "discovered_models": [], "quota": {"label": "TypeVault Catalog", "used": "65 curated OFL/Apache/UFL families", "limit": "Add key for live API sync", "cost": "$0.00"}, "error": None, "recommendation": "Add GOOGLE_FONTS_API_KEY optionally for full directory sync.", "checked_at": now}

                elif provider_id == "unsplash":
                    r, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/photos/random",
                        cancel_event=cancel_event,
                        max_retries=1,
                        params={"count": 1},
                        headers={"Authorization": f"Client-ID {secret}", "Accept-Version": "v1"},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r.status_code == 200:
                        probe = {"status": "connected", "latency_ms": lat, "discovered_models": [], "quota": {"label": "Rate Limit", "used": f"{r.headers.get('X-Ratelimit-Remaining', 'n/a')} left", "limit": r.headers.get("X-Ratelimit-Limit", "50/hr"), "cost": "$0.00"}, "error": None, "checked_at": now}
                    else:
                        ec, rec = classify_external_error(status_code=r.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Unsplash HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "pixabay":
                    r, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/",
                        cancel_event=cancel_event,
                        max_retries=1,
                        params={"key": secret, "q": "studio", "per_page": 3},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r.status_code == 200:
                        probe = {"status": "connected", "latency_ms": lat, "discovered_models": [], "quota": {"label": "Rate Limit (24h cached)", "used": f"{r.headers.get('X-RateLimit-Remaining', 'n/a')} left", "limit": r.headers.get("X-RateLimit-Limit", "100/60s"), "cost": "$0.00"}, "error": None, "checked_at": now}
                    else:
                        ec, rec = classify_external_error(status_code=r.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Pixabay HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "gemini":
                    r, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/models",
                        cancel_event=cancel_event,
                        max_retries=1,
                        headers={"x-goog-api-key": secret or ""},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r.status_code == 200:
                        raw_models = [
                            {
                                "id": str(m.get("name", "")).replace("models/", ""),
                                "name": m.get("displayName") or str(m.get("name", "")).replace("models/", ""),
                                "context_length": m.get("inputTokenLimit"),
                                "supportedGenerationMethods": m.get("supportedGenerationMethods", []),
                            }
                            for m in r.json().get("models", [])
                            if "generateContent" in m.get("supportedGenerationMethods", [])
                        ]
                        discovered = filter_verified_free_models("gemini", raw_models)
                        probe = {"status": "connected", "latency_ms": lat, "discovered_models": discovered, "quota": {"label": "Live Discovery", "used": f"{len(discovered)} generateContent model(s)", "limit": "AI Studio Tier (no quota header)", "cost": "Free/Metered"}, "error": None, "checked_at": now}
                    else:
                        ec, rec = classify_external_error(status_code=r.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Gemini HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "groq":
                    r, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/models",
                        cancel_event=cancel_event,
                        max_retries=1,
                        headers={"Authorization": f"Bearer {secret}"},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r.status_code == 200:
                        raw_models = [{"id": m.get("id"), "name": m.get("id"), "context_length": m.get("context_window")} for m in r.json().get("data", []) if m.get("id")]
                        discovered = filter_verified_free_models("groq", raw_models)
                        rem_req = r.headers.get("x-ratelimit-remaining-requests", "n/a")
                        lim_req = r.headers.get("x-ratelimit-limit-requests", "n/a")
                        rem_tok = r.headers.get("x-ratelimit-remaining-tokens")
                        used_str = f"{rem_req} req" + (f" · {rem_tok} tok" if rem_tok else "")
                        probe = {"status": "connected", "latency_ms": lat, "discovered_models": discovered, "quota": {"label": "Rate Limit (Req/Tok)", "used": used_str, "limit": str(lim_req), "cost": "Free/Usage"}, "error": None, "checked_at": now}
                    else:
                        ec, rec = classify_external_error(status_code=r.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Groq HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "openrouter":
                    r_key, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/auth/key",
                        cancel_event=cancel_event,
                        max_retries=1,
                        headers={"Authorization": f"Bearer {secret}"},
                    )
                    r_mod, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/models",
                        cancel_event=cancel_event,
                        max_retries=1,
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r_key.status_code == 200:
                        info = r_key.json().get("data", {})
                        raw_models = r_mod.json().get("data", []) if r_mod.status_code == 200 else []
                        discovered = filter_verified_free_models("openrouter", raw_models)
                        free_count = sum(1 for m in discovered if m["is_free"])
                        probe = {
                            "status": "connected",
                            "latency_ms": lat,
                            "discovered_models": discovered,
                            "quota": {
                                "label": f"Credits ({free_count} verified $0 models)",
                                "used": f"${info.get('usage', 0):.4f}",
                                "limit": f"${info.get('limit'):.2f}" if info.get("limit") is not None else "Account limit",
                                "cost": "$0 filter active",
                            },
                            "error": None,
                            "checked_at": now,
                        }
                    else:
                        ec, rec = classify_external_error(status_code=r_key.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"OpenRouter HTTP {r_key.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "huggingface":
                    r, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        "https://huggingface.co/api/whoami-v2",
                        cancel_event=cancel_event,
                        max_retries=1,
                        headers={"Authorization": f"Bearer {secret}"},
                    )
                    r_mod, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        "https://huggingface.co/api/models",
                        cancel_event=cancel_event,
                        max_retries=1,
                        params={"pipeline_tag": "text-generation", "inference": "warm", "sort": "downloads", "limit": 20},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r.status_code == 200:
                        user = r.json().get("name", "authenticated")
                        raw_models = [
                            {
                                "id": m.get("id"),
                                "name": m.get("id"),
                                "pipeline_tag": m.get("pipeline_tag"),
                                "tags": m.get("tags") or [],
                                "is_free": True,
                            }
                            for m in (r_mod.json() if r_mod.status_code == 200 else [])
                            if isinstance(m, dict)
                        ]
                        discovered = filter_verified_free_models("huggingface", raw_models)
                        probe = {"status": "connected", "latency_ms": lat, "discovered_models": discovered, "quota": {"label": f"Account ({user})", "used": f"{len(discovered)} live warm models", "limit": "HF Inference Tier", "cost": "Free/Usage"}, "error": None, "checked_at": now}
                    else:
                        ec, rec = classify_external_error(status_code=r.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"Hugging Face HTTP {r.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}

                elif provider_id == "elevenlabs":
                    r_sub, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/user/subscription",
                        cancel_event=cancel_event,
                        max_retries=1,
                        headers={"xi-api-key": secret or ""},
                    )
                    r_mod, _ = await request_with_bounded_retry(
                        client,
                        "GET",
                        f"{spec.base_url}/models",
                        cancel_event=cancel_event,
                        max_retries=1,
                        headers={"xi-api-key": secret or ""},
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    if r_sub.status_code == 200:
                        sub = r_sub.json()
                        discovered = filter_verified_free_models(
                            "elevenlabs",
                            [
                                {
                                    "id": m.get("model_id"),
                                    "name": m.get("name"),
                                    "can_do_text_to_speech": m.get("can_do_text_to_speech", True),
                                    "is_free": sub.get("tier") == "free",
                                    "pricing_label": str(sub.get("tier", "tier")),
                                }
                                for m in (r_mod.json() if r_mod.status_code == 200 else [])
                                if isinstance(m, dict)
                            ],
                        )
                        probe = {
                            "status": "connected",
                            "latency_ms": lat,
                            "discovered_models": discovered,
                            "quota": {
                                "label": "Character Quota",
                                "used": f"{sub.get('character_count', 0):,}",
                                "limit": f"{sub.get('character_limit', 0):,}",
                                "cost": str(sub.get("tier", "free")),
                            },
                            "error": None,
                            "checked_at": now,
                        }
                    else:
                        ec, rec = classify_external_error(status_code=r_sub.status_code)
                        probe = {"status": "error", "latency_ms": lat, "discovered_models": [], "error": f"ElevenLabs HTTP {r_sub.status_code}", "error_class": ec, "recommendation": rec, "checked_at": now}
                else:
                    probe = {"status": "error", "discovered_models": [], "error": "Unsupported provider.", "error_class": "UNSUPPORTED", "checked_at": now}
        except asyncio.CancelledError:
            probe = {"status": "cancelled", "latency_ms": round((time.perf_counter() - t0) * 1000, 1), "discovered_models": [], "error": "Diagnostic cancelled by operator.", "error_class": "CANCELLED", "checked_at": now}
        except Exception as exc:
            ec, rec = classify_external_error(exc=exc)
            probe = {"status": "error", "latency_ms": round((time.perf_counter() - t0) * 1000, 1), "discovered_models": [], "error": f"{spec.name} error: {type(exc).__name__}", "error_class": ec, "recommendation": rec, "checked_at": now}

        self._set_probe(provider_id, probe, workspace_id)
        ok = probe.get("status") in ("connected", "ready")
        self.vault.record_telemetry(
            provider_id,
            workspace_id=workspace_id,
            success=ok,
            latency_ms=probe.get("latency_ms"),
            rate_limited=probe.get("error_class") == "RATE_LIMITED",
            error_class=probe.get("error_class"),
            quota=probe.get("quota"),
        )
        return self._serialize(spec, probe, workspace_id=workspace_id)

    async def discover_models(
        self,
        provider_id: str,
        free_only: Optional[bool] = None,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Run live model discovery for an AI/voice provider with optional verified free-tier filter."""
        refreshed = await self.test_provider(provider_id, workspace_id=workspace_id)
        probe = self._get_probe(provider_id, workspace_id) or {}
        all_models = list(probe.get("discovered_models", []))
        apply_free = self.get_settings(workspace_id).get("free_only_mode", True) if free_only is None else free_only
        models = [m for m in all_models if m.get("is_free")] if apply_free else all_models
        return {
            "provider_id": provider_id,
            "status": refreshed["status"],
            "free_only": apply_free,
            "total_count": len(all_models),
            "models": models,
            "error": refreshed.get("error"),
        }

    def _build_route_order(self, provider_id: Optional[str], workspace_id: Optional[str] = None) -> List[str]:
        settings = self.get_settings(workspace_id)
        fallback_order = list(settings.get("ai_fallback_order", AI_PROVIDER_ORDER))
        active_pref = str(settings.get("active_ai_provider") or "auto").strip().lower()
        if provider_id:
            return [provider_id]
        if active_pref in AI_PROVIDER_ORDER:
            return [active_pref] + [p for p in fallback_order if p != active_pref]
        return fallback_order

    async def _resolve_candidate(
        self,
        pid: str,
        *,
        explicit_provider: Optional[str],
        explicit_model: Optional[str],
        required_capability: Optional[str],
        free_only: bool,
        attempts: List[Dict[str, Any]],
        workspace_id: Optional[str] = None,
    ) -> Optional[Tuple[ProviderDefinition, str, Optional[Dict[str, Any]], List[Dict[str, Any]]]]:
        settings = self.get_settings(workspace_id)
        spec = PROVIDER_DEFINITIONS.get(pid)
        if not spec or spec.category != "ai":
            return None
        if self.is_disabled(pid, workspace_id=workspace_id):
            if settings.get("offline_mode") and not spec.local:
                err_cls = "OFFLINE_BLOCKED"
            elif settings.get("local_only_mode") and not spec.local:
                err_cls = "LOCAL_ONLY_BLOCKED"
            else:
                err_cls = "POLICY_DISABLED"
            attempts.append({"provider": pid, "error_class": err_cls, "error": "Disabled by active mode/policy."})
            return None
        if spec.requires_key and not self.get_secret(pid, workspace_id=workspace_id):
            attempts.append({"provider": pid, "error_class": "UNCONFIGURED", "error": f"Missing {spec.env_var}."})
            return None
        quota_block = self._check_quota_available(pid, workspace_id=workspace_id)
        if quota_block:
            attempts.append({"provider": pid, **quota_block})
            return None

        probe = self._get_probe(pid, workspace_id)
        if not probe or not probe.get("discovered_models"):
            disc = await self.discover_models(pid, free_only=free_only, workspace_id=workspace_id)
            probe = self._get_probe(pid, workspace_id) or {}
            eligible_models = list(disc.get("models", []))
        else:
            raw_models = list(probe.get("discovered_models", []))
            eligible_models = [m for m in raw_models if m.get("is_free")] if free_only else raw_models

        selected = explicit_model if (explicit_provider == pid and explicit_model) else self.get_selected_model(pid, workspace_id)
        model_meta = next((m for m in eligible_models if m.get("id") == selected), None) if selected else None

        if required_capability and model_meta and required_capability not in (model_meta.get("capabilities") or []):
            selected = None

        if not selected:
            if required_capability:
                cap_matches = [m for m in eligible_models if required_capability in (m.get("capabilities") or [])]
                if cap_matches:
                    selected = cap_matches[0]["id"]
                    model_meta = cap_matches[0]
                elif eligible_models:
                    attempts.append({"provider": pid, "error_class": "CAPABILITY_MISMATCH", "error": f"No live model matches required capability '{required_capability}'."})
                    return None
            elif eligible_models:
                selected = eligible_models[0]["id"]
                model_meta = eligible_models[0]

        if not selected:
            attempts.append({"provider": pid, "error_class": "MODEL_UNAVAILABLE", "error": "No eligible live model discovered."})
            return None

        if free_only and pid == "openrouter":
            free_ids = {m["id"] for m in probe.get("discovered_models", []) if m.get("is_free")}
            if free_ids and selected not in free_ids:
                attempts.append({"provider": pid, "error_class": "POLICY_BLOCKED", "error": f"Model '{selected}' is not verified $0 free-tier."})
                return None

        return spec, selected, model_meta, eligible_models

    def _fit_context(
        self,
        prompt: str,
        system_prompt: str,
        messages: Optional[List[Dict[str, str]]],
        max_tokens: int,
        model_meta: Optional[Dict[str, Any]],
        context_window_tokens: Optional[int],
    ) -> Tuple[str, List[Dict[str, str]], Dict[str, Any]]:
        turns: List[Dict[str, str]] = list(messages or [])
        if prompt and (not turns or turns[-1].get("role") != "user" or turns[-1].get("content") != prompt):
            turns.append({"role": "user", "content": prompt})
        limit = context_window_tokens or (model_meta.get("context_length") if model_meta else None) or 8192
        fitted = context_window_manager.fit_conversation(
            turns,
            system_prompt=system_prompt,
            max_context_tokens=int(limit),
            reserved_output_tokens=max_tokens,
        )
        return (
            fitted["system_prompt"],
            fitted["messages"],
            {
                "estimated_input_tokens": fitted["estimated_input_tokens"],
                "max_context_tokens": fitted["max_context_tokens"],
                "truncated_messages": fitted["truncated_count"],
            },
        )

    async def generate_live(
        self,
        prompt: str,
        system_prompt: str = "You are a concise creative strategist.",
        provider_id: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.4,
        max_tokens: int = 384,
        json_mode: bool = False,
        required_capability: Optional[str] = None,
        request_id: Optional[str] = None,
        cancel_event: Optional[asyncio.Event] = None,
        messages: Optional[List[Dict[str, str]]] = None,
        context_window_tokens: Optional[int] = None,
        workspace_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Execute a REAL AI generation using discovered models, capability matching,
        context window management, quota checks, bounded retries, active cancellation,
        and Free-Only / Local-Only / Offline policy routing.
        """
        from engines.security.guards import redact_secrets

        settings = self.get_settings(workspace_id)
        free_only = bool(settings.get("free_only_mode", True))
        req_cap = required_capability or ("json_mode" if json_mode else None)
        order = self._build_route_order(provider_id, workspace_id=workspace_id)

        rid, reg_ev = active_request_registry.register(
            request_id=request_id,
            task=asyncio.current_task(),
            user_id=user_id,
            workspace_id=workspace_id,
        )
        eff_cancel = cancel_event or reg_ev
        attempts: List[Dict[str, Any]] = []

        try:
            for pid in order:
                if eff_cancel.is_set() or reg_ev.is_set():
                    raise asyncio.CancelledError("Generation request cancelled.")
                resolved = await self._resolve_candidate(
                    pid,
                    explicit_provider=provider_id,
                    explicit_model=model,
                    required_capability=req_cap,
                    free_only=free_only,
                    attempts=attempts,
                    workspace_id=workspace_id,
                )
                if not resolved:
                    continue
                spec, selected, model_meta, eligible_models = resolved
                fitted_sys, fitted_msgs, ctx_usage = self._fit_context(
                    prompt, system_prompt, messages, max_tokens, model_meta, context_window_tokens
                )
                eff_prompt = fitted_msgs[-1]["content"] if len(fitted_msgs) == 1 else prompt

                t0 = time.perf_counter()
                try:
                    text, retries_used, resp_quota = await self._call_ai(
                        pid,
                        spec,
                        selected,
                        eff_prompt,
                        fitted_sys,
                        temperature,
                        max_tokens,
                        json_mode,
                        cancel_event=eff_cancel,
                        messages=fitted_msgs if len(fitted_msgs) > 1 else None,
                        workspace_id=workspace_id,
                    )
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    existing_probe = self._get_probe(pid, workspace_id)
                    if resp_quota and existing_probe is not None:
                        existing_probe["quota"] = resp_quota
                    self.vault.record_telemetry(
                        pid,
                        workspace_id=workspace_id,
                        success=True,
                        latency_ms=lat,
                        model=selected,
                        quota=resp_quota,
                    )
                    meta_caps = (model_meta or {}).get("capabilities") or next(
                        (m.get("capabilities", []) for m in eligible_models if m.get("id") == selected), []
                    )
                    return {
                        "request_id": rid,
                        "provider": pid,
                        "provider_name": spec.name,
                        "model": selected,
                        "local": spec.local,
                        "capabilities": meta_caps,
                        "text": text,
                        "latency_ms": lat,
                        "retries_used": retries_used,
                        "quota": resp_quota,
                        "context_usage": ctx_usage,
                        "attempts": attempts,
                    }
                except asyncio.CancelledError:
                    self.vault.record_telemetry(pid, workspace_id=workspace_id, success=False, latency_ms=round((time.perf_counter() - t0) * 1000, 1), model=selected, error_class="CANCELLED")
                    raise
                except httpx.HTTPStatusError as exc:
                    ec, _ = classify_external_error(status_code=exc.response.status_code)
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    self.vault.record_telemetry(pid, workspace_id=workspace_id, success=False, latency_ms=lat, rate_limited=(ec == "RATE_LIMITED"), model=selected, error_class=ec)
                    attempts.append({"provider": pid, "error_class": ec, "error": f"HTTP {exc.response.status_code}"})
                except Exception as exc:
                    ec, _ = classify_external_error(exc=exc)
                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    self.vault.record_telemetry(pid, workspace_id=workspace_id, success=False, latency_ms=lat, rate_limited=(ec == "RATE_LIMITED"), model=selected, error_class=ec)
                    attempts.append({"provider": pid, "error_class": ec, "error": redact_secrets(str(exc))})

            raise RuntimeError(f"No live AI provider succeeded. Attempts: {attempts}")
        finally:
            active_request_registry.unregister(rid)

    async def stream_live(
        self,
        prompt: str,
        system_prompt: str = "You are a concise creative strategist.",
        provider_id: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.4,
        max_tokens: int = 512,
        required_capability: Optional[str] = None,
        request_id: Optional[str] = None,
        cancel_event: Optional[asyncio.Event] = None,
        messages: Optional[List[Dict[str, str]]] = None,
        context_window_tokens: Optional[int] = None,
        workspace_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        Real upstream SSE/NDJSON streaming across Ollama, Gemini, Groq, OpenRouter,
        and Hugging Face with capability routing, context window management,
        quota limits, and mid-stream cancellation.
        """
        from engines.security.guards import redact_secrets

        settings = self.get_settings(workspace_id)
        free_only = bool(settings.get("free_only_mode", True))
        order = self._build_route_order(provider_id, workspace_id=workspace_id)

        rid, reg_ev = active_request_registry.register(
            request_id=request_id,
            task=asyncio.current_task(),
            user_id=user_id,
            workspace_id=workspace_id,
        )
        eff_cancel = cancel_event or reg_ev
        attempts: List[Dict[str, Any]] = []

        try:
            for pid in order:
                if eff_cancel.is_set() or reg_ev.is_set():
                    raise asyncio.CancelledError("Streaming request cancelled.")
                resolved = await self._resolve_candidate(
                    pid,
                    explicit_provider=provider_id,
                    explicit_model=model,
                    required_capability=required_capability or "streaming",
                    free_only=free_only,
                    attempts=attempts,
                    workspace_id=workspace_id,
                )
                if not resolved:
                    continue
                spec, selected, model_meta, _ = resolved
                fitted_sys, fitted_msgs, ctx_usage = self._fit_context(
                    prompt, system_prompt, messages, max_tokens, model_meta, context_window_tokens
                )
                eff_prompt = fitted_msgs[-1]["content"] if len(fitted_msgs) == 1 else prompt
                t0 = time.perf_counter()
                emitted_any = False
                full_text = ""

                try:
                    yield {
                        "event": "meta",
                        "request_id": rid,
                        "provider": pid,
                        "model": selected,
                        "context_usage": ctx_usage,
                    }
                    async for delta in self._stream_ai(
                        pid,
                        spec,
                        selected,
                        eff_prompt,
                        fitted_sys,
                        temperature,
                        max_tokens,
                        cancel_event=eff_cancel,
                        messages=fitted_msgs if len(fitted_msgs) > 1 else None,
                        workspace_id=workspace_id,
                    ):
                        if eff_cancel.is_set() or reg_ev.is_set():
                            raise asyncio.CancelledError("Streaming request cancelled.")
                        if delta:
                            emitted_any = True
                            full_text += delta
                            yield {
                                "event": "chunk",
                                "request_id": rid,
                                "provider": pid,
                                "model": selected,
                                "delta": delta,
                            }

                    lat = round((time.perf_counter() - t0) * 1000, 1)
                    self.vault.record_telemetry(pid, workspace_id=workspace_id, success=True, latency_ms=lat, model=selected)
                    yield {
                        "event": "done",
                        "request_id": rid,
                        "provider": pid,
                        "provider_name": spec.name,
                        "model": selected,
                        "text": full_text.strip(),
                        "latency_ms": lat,
                        "context_usage": ctx_usage,
                        "attempts": attempts,
                    }
                    return
                except asyncio.CancelledError:
                    self.vault.record_telemetry(pid, workspace_id=workspace_id, success=False, latency_ms=round((time.perf_counter() - t0) * 1000, 1), model=selected, error_class="CANCELLED")
                    raise
                except httpx.HTTPStatusError as exc:
                    ec, _ = classify_external_error(status_code=exc.response.status_code)
                    self.vault.record_telemetry(pid, workspace_id=workspace_id, success=False, latency_ms=round((time.perf_counter() - t0) * 1000, 1), rate_limited=(ec == "RATE_LIMITED"), model=selected, error_class=ec)
                    attempts.append({"provider": pid, "error_class": ec, "error": f"HTTP {exc.response.status_code}"})
                    if emitted_any:
                        yield {"event": "error", "request_id": rid, "provider": pid, "error_class": ec, "error": f"Stream interrupted: HTTP {exc.response.status_code}"}
                        return
                except Exception as exc:
                    ec, _ = classify_external_error(exc=exc)
                    self.vault.record_telemetry(pid, workspace_id=workspace_id, success=False, latency_ms=round((time.perf_counter() - t0) * 1000, 1), rate_limited=(ec == "RATE_LIMITED"), model=selected, error_class=ec)
                    safe_err = redact_secrets(str(exc))
                    attempts.append({"provider": pid, "error_class": ec, "error": safe_err})
                    if emitted_any:
                        yield {"event": "error", "request_id": rid, "provider": pid, "error_class": ec, "error": safe_err}
                        return

            raise RuntimeError(f"No live AI streaming provider succeeded. Attempts: {attempts}")
        finally:
            active_request_registry.unregister(rid)

    async def _stream_ai(
        self,
        pid: str,
        spec: ProviderDefinition,
        model: str,
        prompt: str,
        system_prompt: str,
        temperature: float,
        max_tokens: int,
        *,
        cancel_event: Optional[asyncio.Event] = None,
        messages: Optional[List[Dict[str, str]]] = None,
        workspace_id: Optional[str] = None,
    ) -> AsyncIterator[str]:
        secret = self.get_secret(pid, workspace_id=workspace_id)
        async with httpx.AsyncClient(timeout=90.0 if pid == "ollama" else self.timeout) as client:
            if pid == "ollama":
                if messages:
                    url = f"{self.get_ollama_url(workspace_id)}/api/chat"
                    payload: Dict[str, Any] = {
                        "model": model,
                        "messages": [{"role": "system", "content": system_prompt}, *messages],
                        "stream": True,
                        "options": {"temperature": temperature, "num_predict": max_tokens},
                    }
                else:
                    url = f"{self.get_ollama_url(workspace_id)}/api/generate"
                    payload = {
                        "model": model,
                        "prompt": f"{system_prompt}\n\n{prompt}",
                        "stream": True,
                        "options": {"temperature": temperature, "num_predict": max_tokens},
                    }
                async with client.stream("POST", url, json=payload) as resp:
                    resp.raise_for_status()
                    async for raw_line in resp.aiter_lines():
                        if cancel_event and cancel_event.is_set():
                            raise asyncio.CancelledError("Cancelled.")
                        if not raw_line:
                            continue
                        obj = json.loads(raw_line)
                        delta = (obj.get("message") or {}).get("content") or obj.get("response") or ""
                        if delta:
                            yield str(delta)
                        if obj.get("done"):
                            return
                return

            if pid == "gemini":
                contents = (
                    [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]} for m in messages]
                    if messages
                    else [{"parts": [{"text": f"{system_prompt}\n\n{prompt}"}]}]
                )
                payload = {
                    "contents": contents,
                    "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
                }
                if messages and system_prompt:
                    payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
                async with client.stream(
                    "POST",
                    f"{spec.base_url}/models/{model}:streamGenerateContent?alt=sse",
                    headers={"x-goog-api-key": secret or "", "Content-Type": "application/json"},
                    json=payload,
                ) as resp:
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if cancel_event and cancel_event.is_set():
                            raise asyncio.CancelledError("Cancelled.")
                        if not line or not line.startswith("data:"):
                            continue
                        data_str = line[5:].strip()
                        if not data_str or data_str == "[DONE]":
                            continue
                        obj = json.loads(data_str)
                        parts = obj.get("candidates", [{}])[0].get("content", {}).get("parts", [])
                        chunk_txt = "".join(p.get("text", "") for p in parts)
                        if chunk_txt:
                            yield chunk_txt
                return

            url = (
                f"{spec.base_url}/chat/completions"
                if pid in ("groq", "openrouter")
                else f"{spec.base_url}/v1/chat/completions"
            )
            headers = {"Authorization": f"Bearer {secret}", "Content-Type": "application/json"}
            if pid == "openrouter":
                headers["HTTP-Referer"] = "http://127.0.0.1:3002"
                headers["X-Title"] = "Creator Engine"
            chat_msgs = [{"role": "system", "content": system_prompt}, *(messages or [{"role": "user", "content": prompt}])]
            async with client.stream(
                "POST",
                url,
                headers=headers,
                json={
                    "model": model,
                    "messages": chat_msgs,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "stream": True,
                },
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if cancel_event and cancel_event.is_set():
                        raise asyncio.CancelledError("Cancelled.")
                    if not line or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if data_str == "[DONE]":
                        return
                    if not data_str:
                        continue
                    obj = json.loads(data_str)
                    choices = obj.get("choices") or []
                    if not choices:
                        continue
                    delta_txt = (choices[0].get("delta") or {}).get("content") or ""
                    if delta_txt:
                        yield str(delta_txt)

    async def _call_ai(
        self,
        pid: str,
        spec: ProviderDefinition,
        model: str,
        prompt: str,
        system_prompt: str,
        temperature: float,
        max_tokens: int,
        json_mode: bool,
        cancel_event: Optional[asyncio.Event] = None,
        messages: Optional[List[Dict[str, str]]] = None,
        workspace_id: Optional[str] = None,
    ) -> Tuple[str, int, Optional[Dict[str, Any]]]:
        secret = self.get_secret(pid, workspace_id=workspace_id)
        resp_quota: Optional[Dict[str, Any]] = None
        async with httpx.AsyncClient(timeout=90.0 if pid == "ollama" else self.timeout) as client:
            if pid == "ollama":
                if messages:
                    url = f"{self.get_ollama_url(workspace_id)}/api/chat"
                    payload: Dict[str, Any] = {
                        "model": model,
                        "messages": [{"role": "system", "content": system_prompt}, *messages],
                        "stream": False,
                        "options": {"temperature": temperature, "num_predict": max_tokens},
                    }
                else:
                    url = f"{self.get_ollama_url(workspace_id)}/api/generate"
                    payload = {
                        "model": model,
                        "prompt": f"{system_prompt}\n\n{prompt}",
                        "stream": False,
                        "options": {"temperature": temperature, "num_predict": max_tokens},
                    }
                if json_mode:
                    payload["format"] = "json"
                r, retries = await request_with_bounded_retry(
                    client,
                    "POST",
                    url,
                    cancel_event=cancel_event,
                    max_retries=1,
                    json=payload,
                )
                r.raise_for_status()
                body = r.json()
                txt = (body.get("message") or {}).get("content") or body.get("response") or ""
                return txt.strip(), retries, resp_quota

            if pid == "gemini":
                contents = (
                    [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]} for m in messages]
                    if messages
                    else [{"parts": [{"text": f"{system_prompt}\n\n{prompt}"}]}]
                )
                payload = {
                    "contents": contents,
                    "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
                }
                if messages and system_prompt:
                    payload["systemInstruction"] = {"parts": [{"text": system_prompt}]}
                if json_mode:
                    payload["generationConfig"]["responseMimeType"] = "application/json"
                r, retries = await request_with_bounded_retry(
                    client,
                    "POST",
                    f"{spec.base_url}/models/{model}:generateContent",
                    cancel_event=cancel_event,
                    max_retries=2,
                    headers={"x-goog-api-key": secret or "", "Content-Type": "application/json"},
                    json=payload,
                )
                r.raise_for_status()
                parts = r.json().get("candidates", [{}])[0].get("content", {}).get("parts", [])
                return "".join(p.get("text", "") for p in parts).strip(), retries, resp_quota

            url = (
                f"{spec.base_url}/chat/completions"
                if pid in ("groq", "openrouter")
                else f"{spec.base_url}/v1/chat/completions"
            )
            headers = {"Authorization": f"Bearer {secret}", "Content-Type": "application/json"}
            if pid == "openrouter":
                headers["HTTP-Referer"] = "http://127.0.0.1:3002"
                headers["X-Title"] = "Creator Engine"
            chat_msgs = [{"role": "system", "content": system_prompt}, *(messages or [{"role": "user", "content": prompt}])]
            r, retries = await request_with_bounded_retry(
                client,
                "POST",
                url,
                cancel_event=cancel_event,
                max_retries=2,
                headers=headers,
                json={
                    "model": model,
                    "messages": chat_msgs,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )
            r.raise_for_status()
            if pid == "groq" and r.headers.get("x-ratelimit-remaining-requests"):
                rem_r = r.headers.get("x-ratelimit-remaining-requests", "n/a")
                lim_r = r.headers.get("x-ratelimit-limit-requests", "n/a")
                rem_t = r.headers.get("x-ratelimit-remaining-tokens")
                resp_quota = {
                    "label": "Rate Limit (Req/Tok)",
                    "used": f"{rem_r} req" + (f" · {rem_t} tok" if rem_t else ""),
                    "limit": str(lim_r),
                    "cost": "Free/Usage",
                }
            return (r.json()["choices"][0]["message"]["content"] or "").strip(), retries, resp_quota

    async def diagnose_provider(self, provider_id: str, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """Run structured connection diagnostics for a single provider."""
        res = await self.test_provider(provider_id, workspace_id=workspace_id)
        checks = {
            "policy_allowed": not res.get("policy_disabled", False),
            "offline_allowed": not (self.get_settings(workspace_id).get("offline_mode") and not res.get("local")),
            "credential_configured": bool(res.get("configured")),
            "endpoint_reachable": res.get("status") in ("connected", "ready"),
            "models_discovered": len(res.get("discovered_models") or []),
            "quota_available": bool(res.get("quota")),
        }
        return {
            **res,
            "ok": res.get("status") in ("connected", "ready"),
            "checks": checks,
        }

    async def diagnose_all(self, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """Run safe sequential diagnostics across all 13 registered providers."""
        reports: List[Dict[str, Any]] = []
        for pid in PROVIDER_DEFINITIONS.keys():
            reports.append(await self.diagnose_provider(pid, workspace_id=workspace_id))
        healthy = sum(1 for r in reports if r["ok"])
        settings = self.get_settings(workspace_id)
        return {
            "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "total_providers": len(reports),
            "healthy_count": healthy,
            "offline_mode": bool(settings.get("offline_mode", False)),
            "local_only_mode": bool(settings.get("local_only_mode", False)),
            "free_only_mode": bool(settings.get("free_only_mode", True)),
            "quota_limits": dict(settings.get("quota_limits") or {}),
            "reports": reports,
        }

    def get_usage_summary(
        self,
        workspace_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Return persisted non-secret request telemetry & latest quota snapshots."""
        telem = self.vault.get_telemetry(workspace_id=workspace_id)
        settings = self.get_settings(workspace_id)
        limits = settings.get("quota_limits") or {}
        today = time.strftime("%Y-%m-%d", time.gmtime())
        items = []
        for pid, spec in PROVIDER_DEFINITIONS.items():
            t = telem.get(pid, {})
            probe = self._get_probe(pid, workspace_id) or {}
            daily_used = int(t.get("daily_requests", 0)) if t.get("daily_date") == today else 0
            items.append({
                "id": pid,
                "name": spec.name,
                "category": spec.category,
                "requests": int(t.get("requests", 0)),
                "daily_requests": daily_used,
                "quota_limit": limits.get(pid),
                "successes": int(t.get("successes", 0)),
                "errors": int(t.get("errors", 0)),
                "rate_limited": int(t.get("rate_limited", 0)),
                "last_latency_ms": t.get("last_latency_ms"),
                "last_model": t.get("last_model"),
                "last_error_class": t.get("last_error_class"),
                "last_used_at": t.get("last_used_at"),
                "quota": probe.get("quota") or t.get("last_quota"),
            })
        return {
            "providers": items,
            "active_requests": active_request_registry.active_ids(user_id=user_id, workspace_id=workspace_id),
            "local_only_mode": bool(settings.get("local_only_mode", False)),
            "free_only_mode": bool(settings.get("free_only_mode", True)),
            "offline_mode": bool(settings.get("offline_mode", False)),
            "quota_limits": dict(limits),
        }

    async def fetch_google_fonts_live(
        self,
        query: str = "",
        limit: int = 25,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Fetch live Google Fonts Developer API metadata when key & network active, or report TypeVault fallback."""
        from engines.media.font_library import list_catalog_fonts

        q = (query or "").strip()
        offline = bool(self.get_settings(workspace_id).get("offline_mode", False))
        secret = self.get_secret("google_fonts", workspace_id=workspace_id)
        if offline or not secret:
            fallback = list_catalog_fonts(query=q)
            return {
                "source": "typevault_offline_catalog",
                "live_api": False,
                "reason": "Offline Mode active" if offline else "GOOGLE_FONTS_API_KEY not set; using curated 65-family TypeVault catalog.",
                "total_count": fallback["totalCatalogCount"],
                "items": fallback["fonts"][:limit],
            }

        async with httpx.AsyncClient(timeout=12.0) as client:
            r, _ = await request_with_bounded_retry(
                client,
                "GET",
                PROVIDER_DEFINITIONS["google_fonts"].base_url,
                max_retries=1,
                params={"key": secret, "sort": "popularity"},
            )
            r.raise_for_status()
            items = r.json().get("items", [])
            if q:
                ql = q.lower()
                items = [it for it in items if ql in str(it.get("family", "")).lower() or ql in str(it.get("category", "")).lower()]
            return {
                "source": "google_fonts_developer_api",
                "live_api": True,
                "reason": None,
                "total_count": len(items),
                "items": [
                    {
                        "family": it.get("family"),
                        "category": it.get("category"),
                        "variants": it.get("variants", []),
                        "subsets": it.get("subsets", []),
                        "version": it.get("version"),
                    }
                    for it in items[:limit]
                ],
            }

    async def list_elevenlabs_voices(self, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """List authenticated ElevenLabs voices or fail closed when unconfigured/offline."""
        if self.is_disabled("elevenlabs", workspace_id=workspace_id):
            raise RuntimeError("ElevenLabs is paused by active Offline/Local-Only or provider policy.")
        quota_block = self._check_quota_available("elevenlabs", workspace_id=workspace_id)
        if quota_block:
            raise RuntimeError(quota_block["error"])
        secret = self.get_secret("elevenlabs", workspace_id=workspace_id)
        if not secret:
            raise RuntimeError("Missing ELEVENLABS_API_KEY in encrypted local vault.")
        async with httpx.AsyncClient(timeout=12.0) as client:
            r, _ = await request_with_bounded_retry(
                client,
                "GET",
                f"{PROVIDER_DEFINITIONS['elevenlabs'].base_url}/voices",
                max_retries=1,
                headers={"xi-api-key": secret},
            )
            r.raise_for_status()
            voices = [
                {
                    "voice_id": v.get("voice_id"),
                    "name": v.get("name"),
                    "category": v.get("category"),
                    "preview_url": v.get("preview_url"),
                }
                for v in r.json().get("voices", [])
                if v.get("voice_id")
            ]
            return {"voices": voices, "count": len(voices)}

    async def synthesize_elevenlabs_tts(
        self,
        text: str,
        voice_id: str,
        out_path: str,
        model_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Synthesize voiceover audio via ElevenLabs API cleanly and save MP3 bytes."""
        import re
        if not re.match(r"^[A-Za-z0-9_-]{4,64}$", (voice_id or "").strip()):
            raise ValueError("Invalid ElevenLabs voice_id format.")
        if self.is_disabled("elevenlabs", workspace_id=workspace_id):
            raise RuntimeError("ElevenLabs is paused by active Offline/Local-Only or provider policy.")
        quota_block = self._check_quota_available("elevenlabs", workspace_id=workspace_id)
        if quota_block:
            raise RuntimeError(quota_block["error"])
        secret = self.get_secret("elevenlabs", workspace_id=workspace_id)
        if not secret:
            raise RuntimeError("Missing ELEVENLABS_API_KEY in encrypted local vault.")
        eff_model = model_id or self.get_selected_model("elevenlabs", workspace_id=workspace_id) or "eleven_multilingual_v2"
        t0 = time.perf_counter()
        async with httpx.AsyncClient(timeout=30.0) as client:
            r, _ = await request_with_bounded_retry(
                client,
                "POST",
                f"{PROVIDER_DEFINITIONS['elevenlabs'].base_url}/text-to-speech/{voice_id}",
                max_retries=1,
                headers={"xi-api-key": secret, "Accept": "audio/mpeg", "Content-Type": "application/json"},
                json={"text": text, "model_id": eff_model},
            )
            r.raise_for_status()
            os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
            with open(out_path, "wb") as fh:
                fh.write(r.content)
        lat = round((time.perf_counter() - t0) * 1000, 1)
        self.vault.record_telemetry("elevenlabs", workspace_id=workspace_id, success=True, latency_ms=lat, model=eff_model)
        return {
            "provider": "elevenlabs",
            "model_id": eff_model,
            "voice_id": voice_id,
            "file_size_bytes": len(r.content),
            "latency_ms": lat,
            "local_path": out_path,
        }


external_provider_registry = ExternalProviderRegistry()
