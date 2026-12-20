# AI, External API & Copilot Status Audit

**Audit Date:** 2026-12-20  
**Security Rule Observed:** Zero raw API keys exposed; zero unauthorized paid API calls executed; PKR 0 spent.

---

## 1. Environment & Credential Vault State
- **`.env` File:** Not present in repository root (`.env.example` exists).
- **Environment Variables:** All 13 checked keys (`GEMINI_API_KEY`, `GROQ_API_KEY`, `HF_TOKEN`, `HUGGINGFACE_API_KEY`, `OPENROUTER_API_KEY`, `ELEVENLABS_API_KEY`, `UNSPLASH_ACCESS_KEY`, `PIXABAY_API_KEY`, `GOOGLE_FONTS_API_KEY`, `PEXELS_API_KEY`, `OLLAMA_BASE_URL`, `AI_PROVIDER_API_KEY`, `AI_PROVIDER_BASE_URL`) are **UNSET** in the current environment.
- **Encrypted Credential Vault (`storage/providers/vault.enc`):** Directory `storage/providers/` does **not** exist yet (created lazily on first key save using Fernet AES-128-CBC + HMAC-SHA256).
- **Default Vault Policies:** `offline_mode: false`, `local_only_mode: false`, `free_only_mode: true`, `active_ai_provider: "auto"`, `ai_fallback_order: ["ollama", "groq", "gemini", "openrouter", "huggingface"]`, `disabled_providers: ["pexels"]`.

---

## 2. All 13 External Provider Integrations (`PROVIDER_DEFINITIONS`)

| Provider | Category | Auth Required | Local / Keyless | Live Registry Status | Discovered Models | Supported Capabilities | Usage Constraints & Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Ollama** | AI (LLM) | No | Yes (`127.0.0.1:11434`) | `offline` | 0 (daemon not running) | `text_generation`, `live_model_discovery`, `offline`, `json_mode` | Optional local runtime; gracefully reports offline without blocking app |
| **Google Gemini** | AI (LLM) | Yes (`GEMINI_API_KEY`) | No | `not_configured` | 0 | `text_generation`, `live_model_discovery`, `json_mode` | Free-tier supported; models discovered live from `/v1beta/models` |
| **Groq** | AI (LLM) | Yes (`GROQ_API_KEY`) | No | `not_configured` | 0 | `text_generation`, `live_model_discovery`, `quota_telemetry` | Free-tier supported; fast inference; key missing |
| **OpenRouter** | AI (LLM) | Yes (`OPENROUTER_API_KEY`) | No | `not_configured` | 0 | `text_generation`, `live_model_discovery`, `verified_free_filter`, `quota_telemetry` | Enforces exact `prompt=0` & `completion=0` pricing check in Free-Only mode |
| **Hugging Face** | AI (LLM) | Yes (`HF_TOKEN`) | No | `not_configured` | 0 | `text_generation`, `live_model_discovery` | Free-tier inference; key missing |
| **ElevenLabs** | Voice (TTS) | Yes (`ELEVENLABS_API_KEY`) | No | `not_configured` | 0 | `tts`, `live_model_discovery`, `quota_telemetry` | Attribution required on free tier; key missing |
| **Openverse** | Media (Img/Aud) | No | Yes (Keyless) | `ready` | N/A | `image_search`, `audio_search`, `commercial_filter` | Live API ready; attribution required per item license |
| **Unsplash** | Media (Image) | Yes (`UNSPLASH_ACCESS_KEY`) | No | `not_configured` | N/A | `image_search`, `attribution`, `download_tracking`, `quota_telemetry` | Requires download tracking endpoint call per Unsplash API guidelines |
| **Pixabay** | Media (Img/Vid) | Yes (`PIXABAY_API_KEY`) | No | `not_configured` | N/A | `image_search`, `video_search`, `24h_cache`, `quota_telemetry` | Enforces 24h caching policy; key missing |
| **Pexels** | Media (Img/Vid) | Yes (`PEXELS_API_KEY`) | No | `disabled` | N/A | `image_search`, `video_search` | **Explicitly locked/disabled by policy** until API access confirmed |
| **Iconify** | Icons (SVG) | No | Yes (Offline/API) | `ready` | N/A | `icon_search`, `svg_export`, `offline` | Bundled `@iconify-json/lucide` + `@iconify/react` works offline |
| **dotLottie** | Animation | No | Yes (Offline/Local) | `ready` | N/A | `animation_playback`, `local_import`, `offline` | `@lottiefiles/dotlottie-react` player ready |
| **Google Fonts** | Typography | No (Optional key) | Yes (Offline catalog) | `ready` | 65 families | `font_catalog`, `on_demand_offline`, `license_preservation`, `variable_axes` | TypeVault catalog ready; live GitHub/Google fetch optional |

---

## 3. AI Chatbot, Creator Copilot & Local AI Engines

### 3.1 Universal AI Creative Copilot (`AssistantDrawer.tsx` & `engines/intelligence/creative_assistant.py`)
- **Backend Capabilities (10):** Natural-language scene edits + 8-format reflow, Creative Genome + BrandDNA recommendations, copy generation, design/layout suggestions, QualityGate consistency checks (9 checks), asset recommendations, 11-stage campaign planning, translation, script improvement, and workflow DAG creation.
- **Safety Gate:** Mutating actions require `confirmed=True` (two-step confirmation UI verified in `AssistantDrawer.tsx`).
- **Critical UI Wiring Gap Found:** In `apps/studio/src/components/AssistantDrawer.tsx` (lines 71–78), `client.askAssistant(...)` **does not pass `use_live_ai`, `studio_context`, or `messages` (conversation history)**. Consequently, even when a user configures Gemini/Groq/Ollama in `16. Providers & Vault`, the Copilot drawer defaults to `use_live_ai=False` (deterministic rule-based mode) and lacks multi-turn context!

### 3.2 AI Video Generation Registry (`engines/intelligence/video_gen_registry.py`)
- **Configured Providers:** Local ComfyUI (`COMFYUI_BASE_URL`), Google Veo (`GEMINI_API_KEY`), Runway Gen-3/Gen-4 (`RUNWAY_API_SECRET`).
- **Status:** All `unconfigured` (verified in Playwright screenshot `20_mobile_responsive.png`). Fails closed with HTTP 503 when job submission is attempted without a live endpoint. Zero local diffusion weights bundled (8 GB RAM compatibility).

### 3.3 Local Speech & Audio Intelligence (`faster-whisper` & `local_tts.py`)
- **Faster-Whisper (`1.2.1` + `ctranslate2 4.9.0`):** **Verified Working** locally in `tests/test_phase4_ai.py` (extracted 16 kHz mono WAV and ran real transcription without synthetic fallback).
- **Local TTS (`engines/intelligence/local_tts.py`):** Provides offline local voice synthesis endpoints (`/audio/tts/voices`, `/audio/tts/synthesize`), independent of ElevenLabs.
