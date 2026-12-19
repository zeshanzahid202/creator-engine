"""
Creator Engine — Encrypted Local Credential Vault (`engines.intelligence.vault`)
Stores provider API keys and runtime preferences at rest using Fernet
(AES-128-CBC + HMAC-SHA256) in gitignored `storage/providers/`.
Raw secrets are NEVER returned to frontend clients, Git, or logs.
"""

from __future__ import annotations

import json
import os
import stat
import threading
from pathlib import Path
from typing import Any, Dict, Optional

from cryptography.fernet import Fernet, InvalidToken

_REPO_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_VAULT_DIR = _REPO_ROOT / "storage" / "providers"


def mask_secret(value: Optional[str]) -> str:
    """Return a non-reversible masked preview of a secret value."""
    if not value:
        return ""
    cleaned = value.strip()
    if len(cleaned) <= 6:
        return "*" * len(cleaned)
    return f"{cleaned[:3]}••••{cleaned[-4:]}"


class CredentialVault:
    """Thread-safe local encrypted vault for external API keys & provider policies."""

    def __init__(self, storage_dir: Optional[Path] = None):
        self._explicit_dir = Path(storage_dir) if storage_dir else None
        self._lock = threading.RLock()

    @property
    def storage_dir(self) -> Path:
        if self._explicit_dir:
            return self._explicit_dir
        env_dir = os.getenv("PROVIDER_VAULT_DIR", "").strip()
        return Path(env_dir) if env_dir else _DEFAULT_VAULT_DIR

    @property
    def key_file(self) -> Path:
        return self.storage_dir / ".vault.key"

    @property
    def data_file(self) -> Path:
        return self.storage_dir / "vault.enc"

    def _ensure_dir(self) -> None:
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def _get_or_create_fernet(self) -> Fernet:
        self._ensure_dir()
        env_key = os.getenv("PROVIDER_VAULT_KEY", "").strip()
        if env_key:
            return Fernet(env_key.encode("utf-8"))
        if self.key_file.exists():
            key = self.key_file.read_bytes().strip()
        else:
            key = Fernet.generate_key()
            self.key_file.write_bytes(key)
            try:
                os.chmod(self.key_file, stat.S_IRUSR | stat.S_IWUSR)
            except OSError:
                pass
        return Fernet(key)

    def _default_state(self) -> Dict[str, Any]:
        return {
            "credentials": {},
            "settings": {
                "offline_mode": False,
                "free_only_mode": True,
                "ollama_base_url": os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/"),
                "active_ai_provider": "auto",
                "ai_fallback_order": [
                    "ollama",
                    "groq",
                    "gemini",
                    "openrouter",
                    "huggingface",
                ],
                "selected_models": {},  # Populated dynamically from live discovery
                "disabled_providers": ["pexels"],
            },
            "telemetry": {},
        }

    def load(self) -> Dict[str, Any]:
        with self._lock:
            state = self._default_state()
            if not self.data_file.exists():
                return state
            try:
                fernet = self._get_or_create_fernet()
                decrypted = fernet.decrypt(self.data_file.read_bytes())
                parsed = json.loads(decrypted.decode("utf-8"))
                if isinstance(parsed, dict):
                    if isinstance(parsed.get("credentials"), dict):
                        state["credentials"].update(parsed["credentials"])
                    if isinstance(parsed.get("settings"), dict):
                        for k, v in parsed["settings"].items():
                            if k == "selected_models" and isinstance(v, dict):
                                state["settings"]["selected_models"].update(v)
                            else:
                                state["settings"][k] = v
                    if isinstance(parsed.get("telemetry"), dict):
                        state["telemetry"].update(parsed["telemetry"])
                # Always enforce Pexels policy lock
                disabled = set(state["settings"].get("disabled_providers", []))
                disabled.add("pexels")
                state["settings"]["disabled_providers"] = sorted(disabled)
                return state
            except (InvalidToken, ValueError, OSError):
                return state

    def save(self, state: Dict[str, Any]) -> None:
        with self._lock:
            self._ensure_dir()
            fernet = self._get_or_create_fernet()
            encrypted = fernet.encrypt(json.dumps(state, indent=2).encode("utf-8"))
            tmp_path = self.data_file.with_suffix(".enc.tmp")
            tmp_path.write_bytes(encrypted)
            try:
                os.chmod(tmp_path, stat.S_IRUSR | stat.S_IWUSR)
            except OSError:
                pass
            tmp_path.replace(self.data_file)

    def get_secret(self, env_var: str, provider_id: Optional[str] = None) -> Optional[str]:
        """Resolve secret from encrypted vault first, then process environment."""
        state = self.load()
        if provider_id:
            val = str(state.get("credentials", {}).get(provider_id) or "").strip()
            if val:
                return val
        env_val = os.getenv(env_var, "").strip()
        return env_val or None

    def get_secret_source(self, env_var: str, provider_id: str) -> Optional[str]:
        state = self.load()
        if str(state.get("credentials", {}).get(provider_id) or "").strip():
            return "vault"
        if os.getenv(env_var, "").strip():
            return "env"
        return None

    def set_secret(self, provider_id: str, secret_value: str) -> None:
        if provider_id == "pexels":
            raise PermissionError("Pexels is disabled until API access becomes available.")
        state = self.load()
        cleaned = (secret_value or "").strip()
        if cleaned:
            state["credentials"][provider_id] = cleaned
        else:
            state["credentials"].pop(provider_id, None)
        self.save(state)

    def delete_secret(self, provider_id: str) -> None:
        state = self.load()
        state["credentials"].pop(provider_id, None)
        self.save(state)

    def get_settings(self) -> Dict[str, Any]:
        return self.load()["settings"]

    def update_settings(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        state = self.load()
        settings = state["settings"]
        for key in ("offline_mode", "free_only_mode"):
            if key in updates and isinstance(updates[key], bool):
                settings[key] = updates[key]
        if "ai_fallback_order" in updates and isinstance(updates["ai_fallback_order"], list):
            allowed = {"ollama", "groq", "gemini", "openrouter", "huggingface"}
            cleaned = [p for p in updates["ai_fallback_order"] if p in allowed]
            if cleaned:
                settings["ai_fallback_order"] = cleaned
        if "selected_models" in updates and isinstance(updates["selected_models"], dict):
            for k, v in updates["selected_models"].items():
                if isinstance(k, str) and isinstance(v, str) and v.strip():
                    settings["selected_models"][k] = v.strip()
        if "disabled_providers" in updates and isinstance(updates["disabled_providers"], list):
            disabled = {str(p) for p in updates["disabled_providers"]}
            disabled.add("pexels")
            settings["disabled_providers"] = sorted(disabled)
        if "ollama_base_url" in updates and isinstance(updates["ollama_base_url"], str):
            cand_url = updates["ollama_base_url"].strip().rstrip("/")
            if cand_url.startswith(("http://127.0.0.1", "http://localhost", "https://")):
                settings["ollama_base_url"] = cand_url
        if "active_ai_provider" in updates and isinstance(updates["active_ai_provider"], str):
            act = updates["active_ai_provider"].strip().lower()
            if act in ("auto", "ollama", "groq", "gemini", "openrouter", "huggingface"):
                settings["active_ai_provider"] = act
        self.save(state)
        return settings

    def record_telemetry(
        self,
        provider_id: str,
        *,
        success: bool,
        latency_ms: Optional[float] = None,
        rate_limited: bool = False,
        model: Optional[str] = None,
        error_class: Optional[str] = None,
        quota: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Persist non-secret usage/quota telemetry counts without exposing credentials."""
        import time as _time
        with self._lock:
            state = self.load()
            telem = state.setdefault("telemetry", {})
            entry = telem.setdefault(
                provider_id,
                {
                    "requests": 0,
                    "successes": 0,
                    "errors": 0,
                    "rate_limited": 0,
                    "last_latency_ms": None,
                    "last_model": None,
                    "last_error_class": None,
                    "last_used_at": None,
                    "last_quota": None,
                },
            )
            entry["requests"] = int(entry.get("requests", 0)) + 1
            if success:
                entry["successes"] = int(entry.get("successes", 0)) + 1
                entry["last_error_class"] = None
            else:
                entry["errors"] = int(entry.get("errors", 0)) + 1
                entry["last_error_class"] = error_class
            if rate_limited:
                entry["rate_limited"] = int(entry.get("rate_limited", 0)) + 1
            if latency_ms is not None:
                entry["last_latency_ms"] = round(float(latency_ms), 1)
            if model:
                entry["last_model"] = model
            if quota:
                entry["last_quota"] = quota
            entry["last_used_at"] = _time.strftime("%Y-%m-%dT%H:%M:%SZ", _time.gmtime())
            self.save(state)

    def get_telemetry(self) -> Dict[str, Any]:
        return dict(self.load().get("telemetry", {}))


credential_vault = CredentialVault()
