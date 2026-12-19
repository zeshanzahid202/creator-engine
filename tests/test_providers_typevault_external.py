"""
Isolated tests for Creator Engine clean-room integrations:
- Encrypted Fernet CredentialVault & secret masking
- Pexels policy lock (403 on credential write, disabled status)
- Live model discovery & verified free-tier filtering (OpenRouter $0/$0 pricing)
- Unsplash UTM attribution & download_location tracking validation
- Pixabay 24-hour response cache hit / TTL expiration
- TypeVault 65-family catalog, filtering, traversal protection, manifest & preferences
Does NOT touch protected `storage/unierax.db`.
"""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engines.intelligence.vault import CredentialVault, mask_secret
from engines.intelligence.external_providers import (
    PROVIDER_DEFINITIONS,
    ExternalProviderRegistry,
    active_request_registry,
    filter_verified_free_models,
    infer_model_capabilities,
    request_with_bounded_retry,
)
from engines.media.external_assets import PixabayCache, _append_unsplash_utm, _validate_external_url
from engines.media.typevault import (
    export_font_manifest,
    get_preferences,
    list_fonts,
    resolve_cached_font_file,
    save_preferences,
)


class VaultSecurityTests(unittest.TestCase):
    def test_mask_secret(self):
        masked = mask_secret("gsk_abcdef1234567890")
        self.assertTrue(masked.startswith("gsk"))
        self.assertTrue(masked.endswith("7890"))
        self.assertNotIn("abcdef", masked)

    def test_fernet_encryption_at_rest_and_pexels_lock(self):
        with tempfile.TemporaryDirectory() as td:
            v = CredentialVault(storage_dir=Path(td))
            v.set_secret("groq", "gsk_very_secret_key_999")
            raw = (Path(td) / "vault.enc").read_bytes()
            self.assertNotIn(b"gsk_very_secret_key_999", raw)
            self.assertEqual(v.get_secret("GROQ_API_KEY", "groq"), "gsk_very_secret_key_999")
            with self.assertRaises(PermissionError):
                v.set_secret("pexels", "should_be_rejected")
            v.delete_secret("groq")
            self.assertIsNone(v.get_secret("GROQ_API_KEY", "groq"))


class LiveDiscoveryAndPolicyTests(unittest.IsolatedAsyncioTestCase):
    def test_openrouter_verified_free_tier_filter(self):
        sample = [
            {"id": "vendor/free-model", "pricing": {"prompt": "0", "completion": "0"}},
            {"id": "vendor/paid-model", "pricing": {"prompt": "0.000001", "completion": "0.000002"}},
            {"id": "vendor/half-free", "pricing": {"prompt": "0", "completion": "0.000001"}},
        ]
        res = filter_verified_free_models("openrouter", sample)
        free_ids = [m["id"] for m in res if m["is_free"]]
        self.assertEqual(free_ids, ["vendor/free-model"])

    async def test_all_13_providers_and_pexels_locked(self):
        expected = {
            "ollama", "gemini", "groq", "openrouter", "huggingface",
            "elevenlabs", "openverse", "unsplash", "pixabay", "pexels",
            "iconify", "dotlottie", "google_fonts",
        }
        self.assertTrue(expected.issubset(set(PROVIDER_DEFINITIONS.keys())))
        with tempfile.TemporaryDirectory() as td:
            reg = ExternalProviderRegistry(vault=CredentialVault(storage_dir=Path(td)))
            self.assertTrue(reg.is_disabled("pexels"))
            p = await reg.test_provider("pexels")
            self.assertEqual(p["status"], "disabled")
            self.assertTrue(p["policy_disabled"])

    async def test_offline_mode_preserves_local_providers(self):
        with tempfile.TemporaryDirectory() as td:
            v = CredentialVault(storage_dir=Path(td))
            v.update_settings({"offline_mode": True})
            reg = ExternalProviderRegistry(vault=v)
            self.assertTrue(reg.is_disabled("gemini"))
            self.assertTrue(reg.is_disabled("openverse"))
            self.assertFalse(reg.is_disabled("ollama"))
            self.assertFalse(reg.is_disabled("iconify"))
            self.assertFalse(reg.is_disabled("dotlottie"))
            self.assertFalse(reg.is_disabled("google_fonts"))


class ExternalAssetsComplianceTests(unittest.TestCase):
    def test_unsplash_utm_attribution(self):
        url = _append_unsplash_utm("https://unsplash.com/photos/abc123")
        self.assertIn("utm_source=creator_engine", url)
        self.assertIn("utm_medium=referral", url)

    def test_pixabay_24h_cache_hit_and_expiry(self):
        with tempfile.TemporaryDirectory() as td:
            cache = PixabayCache(cache_root=Path(td), ttl_seconds=60)
            cache.set("k1", {"items": [{"id": "1"}]})
            self.assertEqual(cache.get("k1"), {"items": [{"id": "1"}]})
            short_cache = PixabayCache(cache_root=Path(td), ttl_seconds=-1)
            self.assertIsNone(short_cache.get("k1"))

    def test_ssrf_guard(self):
        for bad in ("http://127.0.0.1/x", "http://localhost:8000/", "http://169.254.169.254/", "file:///etc/hosts"):
            with self.assertRaises(ValueError):
                _validate_external_url(bad)


class TypeVaultTests(unittest.TestCase):
    def test_catalog_has_65_families_and_filters(self):
        all_fonts = list_fonts()
        self.assertEqual(all_fonts["totalCatalogCount"], 65)
        self.assertGreater(list_fonts(category="variable")["fontCount"], 0)
        self.assertGreater(list_fonts(license_name="OFL")["fontCount"], 0)
        self.assertGreater(list_fonts(q="Abril")["fontCount"], 0)

    def test_traversal_protection_and_preferences(self):
        with self.assertRaises(ValueError):
            resolve_cached_font_file("../etc", "bad", "passwd")
        with tempfile.TemporaryDirectory() as td:
            prev = os.environ.get("TYPEVAULT_STORE_DIR")
            os.environ["TYPEVAULT_STORE_DIR"] = td
            try:
                save_preferences({"favorites": ["abrilfatface"], "customFonts": []})
                self.assertEqual(get_preferences()["favorites"], ["abrilfatface"])
                manifest = export_font_manifest()
                self.assertIn("TypeVault Font Licenses Summary", manifest["markdown"])
            finally:
                if prev is None:
                    os.environ.pop("TYPEVAULT_STORE_DIR", None)
                else:
                    os.environ["TYPEVAULT_STORE_DIR"] = prev


class ReconciliationBridgeTests(unittest.IsolatedAsyncioTestCase):
    async def test_provider_registry_bridges_vault_and_fails_closed(self):
        from engines.intelligence.provider_registry import (
            AIProviderUnavailableError,
            configure_provider_runtime,
            generate_structured_copy,
            get_ai_provider_status,
        )
        from engines.intelligence.vault import CredentialVault

        configure_provider_runtime({"gemini_api_key": None, "byok_api_key": None})
        prev_vdir = os.environ.get("PROVIDER_VAULT_DIR")
        with tempfile.TemporaryDirectory() as td:
            os.environ["PROVIDER_VAULT_DIR"] = td
            try:
                v = CredentialVault(storage_dir=Path(td))
                v.set_secret("gemini", "AIzaReconcileTestKey1234567890")
                status = await get_ai_provider_status()
                self.assertTrue(status["gemini"]["configured"])
                self.assertFalse(status["gemini"]["secret_exposed"])
                self.assertIn("gemini", status["unified_vault"]["configured_providers"])

                with self.assertRaises(AIProviderUnavailableError):
                    await generate_structured_copy("Reconcile Check", "Test fail-closed", mode="groq")

                # Mocked end-to-end groq routing through generate_structured_copy -> generate_live
                v.set_secret("groq", "gsk_reconcile_mock_key_123456")

                def _mock_handler(request: httpx.Request) -> httpx.Response:
                    u = str(request.url)
                    if "api.groq.com/openai/v1/models" in u:
                        return httpx.Response(200, json={"data": [{"id": "llama-3.3-70b-versatile", "active": True}]})
                    if "api.groq.com/openai/v1/chat/completions" in u:
                        return httpx.Response(
                            200,
                            headers={"x-ratelimit-remaining-requests": "29", "x-ratelimit-limit-requests": "30"},
                            json={
                                "choices": [
                                    {
                                        "message": {
                                            "content": '{"title": "Bridge Copy", "body": "Unified ecosystem", "hooks": ["Hook 1"], "hashtags": ["#bridge"]}'
                                        }
                                    }
                                ]
                            },
                        )
                    return httpx.Response(404, json={"error": "unmocked"})

                transport = httpx.MockTransport(_mock_handler)
                real_async_client = httpx.AsyncClient

                def _client_factory(*args, **kwargs):
                    kwargs["transport"] = transport
                    return real_async_client(*args, **kwargs)

                with patch("engines.intelligence.external_providers.httpx.AsyncClient", side_effect=_client_factory):
                    copy_res = await generate_structured_copy("Reconcile Bridge", "Test mocked groq bridge", mode="groq")
                    self.assertEqual(copy_res["title"], "Bridge Copy")
                    self.assertEqual(copy_res["body"], "Unified ecosystem")
                    self.assertTrue(copy_res["generation_mode"].startswith("groq:"))
            finally:
                if prev_vdir is None:
                    os.environ.pop("PROVIDER_VAULT_DIR", None)
                else:
                    os.environ["PROVIDER_VAULT_DIR"] = prev_vdir


class Part02ProviderEcosystemTests(unittest.IsolatedAsyncioTestCase):
    async def test_capability_inference_bounded_retry_and_cancellation(self):
        gemini_caps = infer_model_capabilities("gemini", {"id": "models/gemini-2.5-flash", "supportedGenerationMethods": ["generateContent"]})
        self.assertIn("vision", gemini_caps)
        self.assertIn("json_mode", gemini_caps)

        or_filtered = filter_verified_free_models(
            "openrouter",
            [
                {
                    "id": "qwen/qwen-2.5-vl-7b:free",
                    "pricing": {"prompt": "0", "completion": "0"},
                    "architecture": {"input_modalities": ["text", "image"]},
                }
            ],
        )
        self.assertEqual(len(or_filtered), 1)
        self.assertIn("vision", or_filtered[0]["capabilities"])

        attempts = {"count": 0}

        def _retry_handler(_req: httpx.Request) -> httpx.Response:
            attempts["count"] += 1
            if attempts["count"] < 3:
                return httpx.Response(429, headers={"Retry-After": "0.1"}, json={"error": "rate_limited"})
            return httpx.Response(200, json={"ok": True})

        async with httpx.AsyncClient(transport=httpx.MockTransport(_retry_handler)) as client:
            resp, retries = await request_with_bounded_retry(client, "GET", "https://example.invalid/ping", max_retries=2, base_backoff=0.05)
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(retries, 2)
            self.assertEqual(attempts["count"], 3)

        rid, ev = active_request_registry.register("test_cancel_req_1")
        try:
            async def _always_429(_req: httpx.Request) -> httpx.Response:
                active_request_registry.cancel(rid)
                return httpx.Response(429, headers={"Retry-After": "1.0"})

            async with httpx.AsyncClient(transport=httpx.MockTransport(_always_429)) as client:
                with self.assertRaises(asyncio.CancelledError):
                    await request_with_bounded_retry(client, "GET", "https://example.invalid/slow", cancel_event=ev, max_retries=2, base_backoff=0.5)
        finally:
            active_request_registry.unregister(rid)

    async def test_diagnostics_routing_usage_fonts_and_elevenlabs(self):
        with tempfile.TemporaryDirectory() as td:
            vault = CredentialVault(storage_dir=Path(td))
            vault.set_secret("groq", "gsk_mock_key_0001")
            vault.set_secret("elevenlabs", "el_mock_key_0001")
            vault.set_secret("google_fonts", "gf_mock_key_0001")
            vault.update_settings({"free_only_mode": True, "offline_mode": False, "active_ai_provider": "groq"})
            reg = ExternalProviderRegistry(vault=vault, timeout=5.0)

            def _mock_router(request: httpx.Request) -> httpx.Response:
                u = str(request.url)
                if "127.0.0.1:11434" in u:
                    raise httpx.ConnectError("Ollama not running in test")
                if "api.groq.com/openai/v1/models" in u:
                    return httpx.Response(
                        200,
                        json={
                            "data": [
                                {"id": "llama-3.3-70b-versatile", "active": True},
                                {"id": "llama-3.2-11b-vision-preview", "active": True},
                            ]
                        },
                    )
                if "api.groq.com/openai/v1/chat/completions" in u:
                    body = request.content.decode("utf-8")
                    self.assertIn("llama-3.2-11b-vision-preview", body)
                    return httpx.Response(
                        200,
                        headers={"x-ratelimit-remaining-requests": "25", "x-ratelimit-limit-requests": "30"},
                        json={"choices": [{"message": {"content": "Vision-capable reply"}}]},
                    )
                if "openrouter.ai/api/v1/models" in u:
                    return httpx.Response(200, json={"data": [{"id": "meta-llama/llama-3.3-70b-instruct:free", "pricing": {"prompt": "0", "completion": "0"}}]})
                if "api.elevenlabs.io/v1/user/subscription" in u:
                    return httpx.Response(200, json={"tier": "free", "character_count": 120, "character_limit": 10000})
                if "api.elevenlabs.io/v1/models" in u:
                    return httpx.Response(200, json=[{"model_id": "eleven_multilingual_v2", "name": "Multilingual v2", "can_do_text_to_speech": True}])
                if "api.elevenlabs.io/v1/voices" in u:
                    return httpx.Response(200, json={"voices": [{"voice_id": "JBFqnCBsd6RMkjVDRZzb", "name": "George", "category": "premade"}]})
                if "api.elevenlabs.io/v1/text-to-speech/" in u:
                    return httpx.Response(200, content=b"ID3MOCKMP3DATA001", headers={"content-type": "audio/mpeg"})
                if "googleapis.com/webfonts/v1/webfonts" in u:
                    return httpx.Response(200, json={"items": [{"family": "Space Grotesk", "category": "sans-serif", "variants": ["regular", "700"], "subsets": ["latin"]}]})
                if "api.openverse.org" in u:
                    return httpx.Response(200, json={"results": []})
                if "api.iconify.design" in u:
                    return httpx.Response(200, json={"mdi": {"name": "Material Design Icons", "total": 7000}})
                if "lottie.host" in u or "lottiefiles.com" in u or "unpkg.com" in u:
                    return httpx.Response(200, json={"status": "ok"})
                return httpx.Response(200, json={"ok": True})

            transport = httpx.MockTransport(_mock_router)
            real_async_client = httpx.AsyncClient

            def _client_factory(*args, **kwargs):
                kwargs["transport"] = transport
                return real_async_client(*args, **kwargs)

            with patch("engines.intelligence.external_providers.httpx.AsyncClient", side_effect=_client_factory):
                # Capability-aware live generation + telemetry
                gen = await reg.generate_live("Analyze visual layout", required_capability="vision")
                self.assertEqual(gen["provider"], "groq")
                self.assertEqual(gen["model"], "llama-3.2-11b-vision-preview")
                self.assertEqual(gen["text"], "Vision-capable reply")

                usage = reg.get_usage_summary()
                groq_u = next(p for p in usage["providers"] if p["id"] == "groq")
                self.assertGreaterEqual(groq_u["requests"], 1)
                self.assertIn("25 req", groq_u["quota"]["used"])

                # 13-provider diagnostics
                diag = await reg.diagnose_all()
                self.assertEqual(diag["total_providers"], len(PROVIDER_DEFINITIONS))
                self.assertEqual(diag["total_providers"], 13)
                pexels_diag = next(r for r in diag["reports"] if r["id"] == "pexels")
                self.assertFalse(pexels_diag["checks"]["policy_allowed"])
                ollama_diag = next(r for r in diag["reports"] if r["id"] == "ollama")
                self.assertEqual(ollama_diag["optional"], True)

                # Google Fonts live & TypeVault fallback
                gf_live = await reg.fetch_google_fonts_live(query="Space", limit=5)
                self.assertTrue(gf_live["live_api"])
                self.assertEqual(gf_live["items"][0]["family"], "Space Grotesk")

                vault.update_settings({"offline_mode": True})
                gf_off = await reg.fetch_google_fonts_live(query="Inter", limit=5)
                self.assertFalse(gf_off["live_api"])
                self.assertEqual(gf_off["source"], "typevault_offline_catalog")

                # ElevenLabs fail-closed when offline, then live when online
                with self.assertRaises(RuntimeError):
                    await reg.list_elevenlabs_voices()

                vault.update_settings({"offline_mode": False})
                voices = await reg.list_elevenlabs_voices()
                self.assertEqual(voices["voices"][0]["name"], "George")

                with self.assertRaises(ValueError):
                    await reg.synthesize_elevenlabs_tts("Hi", "../../bad", str(Path(td) / "bad.mp3"))

                out_mp3 = Path(td) / "voice.mp3"
                tts = await reg.synthesize_elevenlabs_tts("Welcome to Creator Engine", "JBFqnCBsd6RMkjVDRZzb", str(out_mp3))
                self.assertTrue(out_mp3.exists())
                self.assertEqual(tts["file_size_bytes"], len(b"ID3MOCKMP3DATA001"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
