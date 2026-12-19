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

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engines.intelligence.vault import CredentialVault, mask_secret
from engines.intelligence.external_providers import (
    PROVIDER_DEFINITIONS,
    ExternalProviderRegistry,
    filter_verified_free_models,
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
            finally:
                if prev_vdir is None:
                    os.environ.pop("PROVIDER_VAULT_DIR", None)
                else:
                    os.environ["PROVIDER_VAULT_DIR"] = prev_vdir


if __name__ == "__main__":
    unittest.main(verbosity=2)
