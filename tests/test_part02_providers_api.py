"""Part 02 FastAPI integration tests for external provider diagnostics, usage telemetry, routing, cancellation, fonts, and ElevenLabs TTS."""

from __future__ import annotations

import asyncio
import json
import uuid
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.core.database import init_db
from app.main import app
from engines.intelligence.external_providers import active_request_registry, external_provider_registry


def test_part02_providers_api_ecosystem_end_to_end():
    asyncio.run(init_db())
    email = f"p2_{uuid.uuid4().hex[:8]}@example.test"
    pw = "StrongPart02!2026"

    with TestClient(app) as client:
        r_reg = client.post("/api/v1/auth/register", json={"email": email, "password": pw, "full_name": "Part 02 Operator"})
        assert r_reg.status_code == 200
        tok = r_reg.json()["data"]["access_token"]
        hdr = {"Authorization": f"Bearer {tok}"}

        ws_id = client.get("/api/v1/workspaces/", headers=hdr).json()["data"][0]["id"]
        proj_id = client.post("/api/v1/projects/", headers=hdr, json={"workspace_id": ws_id, "title": "Part 02 Launch"}).json()["data"]["id"]

        def _mock_router(request: httpx.Request) -> httpx.Response:
            u = str(request.url)
            if "127.0.0.1:11434" in u or "127.0.0.1:11435" in u:
                raise httpx.ConnectError("Ollama absent in automated CI")
            if "api.groq.com/openai/v1/models" in u:
                return httpx.Response(
                    200,
                    json={"data": [{"id": "llama-3.3-70b-versatile", "active": True}, {"id": "llama-3.2-11b-vision-preview", "active": True}]},
                )
            if "api.groq.com/openai/v1/chat/completions" in u:
                return httpx.Response(
                    200,
                    headers={"x-ratelimit-remaining-requests": "27", "x-ratelimit-limit-requests": "30"},
                    json={"choices": [{"message": {"content": '{"status":"ok","copy":"Atelier Launch"}'}}]},
                )
            if "api.elevenlabs.io/v1/user/subscription" in u:
                return httpx.Response(200, json={"tier": "starter", "character_count": 500, "character_limit": 30000})
            if "api.elevenlabs.io/v1/models" in u:
                return httpx.Response(200, json=[{"model_id": "eleven_multilingual_v2", "name": "Multilingual v2", "can_do_text_to_speech": True}])
            if "api.elevenlabs.io/v1/voices" in u:
                return httpx.Response(200, json={"voices": [{"voice_id": "EXAVITQu4vr4xnSDxMaL", "name": "Sarah", "category": "premade"}]})
            if "api.elevenlabs.io/v1/text-to-speech/" in u:
                return httpx.Response(200, content=b"ID3PART02VOICEMP3", headers={"content-type": "audio/mpeg"})
            if "googleapis.com/webfonts/v1/webfonts" in u:
                return httpx.Response(200, json={"items": [{"family": "Inter", "category": "sans-serif", "variants": ["regular", "600"], "subsets": ["latin"]}]})
            if "api.openverse.org" in u:
                return httpx.Response(200, json={"results": []})
            if "api.iconify.design" in u:
                return httpx.Response(200, json={"lucide": {"name": "Lucide", "total": 1500}})
            return httpx.Response(200, json={"ok": True})

        transport = httpx.MockTransport(_mock_router)
        real_async_client = httpx.AsyncClient

        def _client_factory(*args, **kwargs):
            kwargs["transport"] = transport
            return real_async_client(*args, **kwargs)

        try:
            with patch("engines.intelligence.external_providers.httpx.AsyncClient", side_effect=_client_factory):
                # 1. Pexels locked policy check (403 on credential write)
                r_px = client.put("/api/v1/providers/pexels/credential", headers=hdr, json={"workspace_id": ws_id, "api_key": "pexels-blocked"})
                assert r_px.status_code == 403

                # 2. Save Groq & ElevenLabs credentials cleanly without secret leakage
                r_groq = client.put("/api/v1/providers/groq/credential", headers=hdr, json={"workspace_id": ws_id, "api_key": "gsk_part02_secret_0001"})
                assert r_groq.status_code == 200
                assert "gsk_part02_secret_0001" not in json.dumps(r_groq.json())
                assert r_groq.json()["data"]["status"] == "connected"

                # 3. Settings update with Ollama URL + Active AI Provider
                r_set = client.post(
                    "/api/v1/providers/settings",
                    headers=hdr,
                    json={"workspace_id": ws_id, "active_ai_provider": "groq", "ollama_base_url": "http://127.0.0.1:11435", "free_only_mode": True, "offline_mode": False},
                )
                assert r_set.status_code == 200
                sdata = r_set.json()["data"]["settings"]
                assert sdata["active_ai_provider"] == "groq"
                assert sdata["ollama_base_url"] == "http://127.0.0.1:11435"

                # 4. Capability-aware live generation
                r_gen = client.post(
                    "/api/v1/providers/ai/generate",
                    headers=hdr,
                    json={"workspace_id": ws_id, "prompt": "Return launch JSON", "required_capability": "json_mode", "json_mode": True, "request_id": "p2_gen_req"},
                )
                assert r_gen.status_code == 200
                assert r_gen.json()["data"]["provider"] == "groq"

                # 5. Usage telemetry & quota snapshot (workspace-scoped)
                r_use = client.get(f"/api/v1/providers/usage?workspace_id={ws_id}", headers=hdr)
                assert r_use.status_code == 200
                groq_u = next(p for p in r_use.json()["data"]["providers"] if p["id"] == "groq")
                assert groq_u["requests"] >= 1
                assert "27 req" in groq_u["quota"]["used"]
                assert groq_u["quota"]["limit"] == "30"

                # 6. Full 13-provider diagnostics & single-provider 404 check
                r_diag = client.post(f"/api/v1/providers/diagnostics?workspace_id={ws_id}", headers=hdr)
                assert r_diag.status_code == 200
                diag = r_diag.json()["data"]
                assert diag["total_providers"] == 13
                assert len(diag["reports"]) == 13

                r_d1 = client.post(f"/api/v1/providers/groq/diagnose?workspace_id={ws_id}", headers=hdr)
                assert r_d1.status_code == 200 and r_d1.json()["data"]["ok"] is True

                r_d404 = client.post(f"/api/v1/providers/unknown_x/diagnose?workspace_id={ws_id}", headers=hdr)
                assert r_d404.status_code == 404

                # 7. Active requests & cancellation endpoint
                rid, _ev = active_request_registry.register("manual_cancel_probe", workspace_id=ws_id)
                try:
                    r_act = client.get(f"/api/v1/providers/requests/active?workspace_id={ws_id}", headers=hdr)
                    assert r_act.status_code == 200 and rid in r_act.json()["data"]["active_requests"]
                    r_can = client.post(f"/api/v1/providers/requests/{rid}/cancel", headers=hdr)
                    assert r_can.status_code == 200 and r_can.json()["data"]["cancelled"] is True
                finally:
                    active_request_registry.unregister(rid)

                # 8. Google Fonts live fallback -> TypeVault 65-family catalog
                r_gf = client.get("/api/v1/providers/google-fonts/live?q=Inter", headers=hdr)
                assert r_gf.status_code == 200
                assert r_gf.json()["data"]["source"] == "typevault_offline_catalog"
                assert r_gf.json()["data"]["total_count"] >= 65

                # 9. ElevenLabs fail-closed unconfigured (503), bad voice_id (400), and mocked TTS -> MediaAsset stream
                r_el_unconf = client.get(f"/api/v1/providers/elevenlabs/voices?workspace_id={ws_id}", headers=hdr)
                assert r_el_unconf.status_code == 503

                assert client.put("/api/v1/providers/elevenlabs/credential", headers=hdr, json={"workspace_id": ws_id, "api_key": "el_part02_secret_0001"}).status_code == 200
                r_voices = client.get(f"/api/v1/providers/elevenlabs/voices?workspace_id={ws_id}", headers=hdr)
                assert r_voices.status_code == 200 and r_voices.json()["data"]["voices"][0]["name"] == "Sarah"

                r_bad_tts = client.post(
                    "/api/v1/providers/elevenlabs/tts",
                    headers=hdr,
                    json={"workspace_id": ws_id, "project_id": proj_id, "voice_id": "../bad!", "text": "Invalid voice ID test"},
                )
                assert r_bad_tts.status_code == 400

                r_tts = client.post(
                    "/api/v1/providers/elevenlabs/tts",
                    headers=hdr,
                    json={"workspace_id": ws_id, "project_id": proj_id, "voice_id": "EXAVITQu4vr4xnSDxMaL", "text": "Creator Engine Part 02 verified."},
                )
                assert r_tts.status_code == 201
                stream_url = r_tts.json()["data"]["stream_url"]
                r_dl = client.get(stream_url, headers=hdr)
                assert r_dl.status_code == 200 and r_dl.content == b"ID3PART02VOICEMP3"
        finally:
            external_provider_registry.vault.delete_secret("groq", workspace_id=ws_id)
            external_provider_registry.vault.delete_secret("elevenlabs", workspace_id=ws_id)
            external_provider_registry.vault.update_settings(
                {"ollama_base_url": "http://127.0.0.1:11434", "active_ai_provider": "auto"},
                workspace_id=ws_id,
            )
