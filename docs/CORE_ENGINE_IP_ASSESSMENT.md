# Creator Engine — Core Engine Intellectual Property & Technical Assessment (`docs/CORE_ENGINE_IP_ASSESSMENT.md`)

**Audit Date:** 2026-12-16  
**Scope:** Independent engineering verification of Creator Engine's five architectural engines.  
**Legal Clarity Statement:** Zero patent claims or exclusive ownership of third-party open-source dependencies (`OpenCV`, `NumPy`, `FFmpeg`, `SQLAlchemy`, `React`) are claimed. "Original UniEraX IP" refers strictly to independently authored Python/TypeScript source code clean-room developed inside this repository (pending execution of `CB-05` formal Founder-to-Entity Assignment Deed).

---

## 1. SceneGraph Engine (`SceneGraph v1.0` & Deterministic Reflow)
- **Source Locations:** `engines/reflow/scene_graph.py`, `engines/reflow/reflow_solver.py`, `engines/shared_contracts/`, `packages/scene-engine/` (TypeScript parity), `apps/studio/src/components/DesignCanvasStudio.tsx`.
- **Verified Capabilities:**
  - Strict cross-language JSON schema (`schemaVersion: "1.0.0"`) validated identically in Python (`validate_scene_graph`) and TypeScript (`node tests/test_ts_contracts.mjs`).
  - Nested ordered layer hierarchy (`logo_slot`, `text`, `image`, `shape`) with affine transforms (`x`, `y`, `width`, `height`, `rotation`, `opacity`, `zIndex`), lock/visibility toggles, and `$dna.*` token bindings.
  - Deterministic SHA-256 content fingerprinting (`compute_scene_hash`), versioned snapshot history (`SceneRevision`), undo/restore (`POST /api/v1/scenes/{id}/restore/{version_no}`), and 5-stage reflow across `1:1`, `9:16`, `16:9`, and `4:5` with platform safe zones (`PLATFORM_SAFE_ZONES`).
  - Verified live demo output (`2026-12-16`): deterministic `hero.svg` (`1,784` B), `hero.png` (`54,448` B), `hero.pdf` (`79,358` B).
- **Original Contribution vs. Third-Party:** Original schema design, coordinate reflow math, token-binding rules, and canvas-to-SVG/raster pipeline; third-party runtime relies solely on standard Python `json`/`hashlib`/`cv2`/`numpy` and React/SVG DOM.
- **Technical Limitations:** No bezier vector path editor or multi-user CRDT concurrent editing.
- **Transferability Status:** Clean-room, `0` `@hatch` contamination; transferable upon `CB-05` signature.

---

## 2. BrandDNA Engine & Explainable `QualityGate`
- **Source Locations:** `engines/quality/brand_dna.py`, `packages/brand-engine/`, `apps/api/app/api/v1/endpoints/brands.py`, `apps/api/app/api/v1/endpoints/writing.py` (`_evaluate_copy_compliance`).
- **Verified Capabilities:**
  - Structured JSON identity profile (`BrandDNAV1`) encoding semantic color palettes, primary/secondary typography, logo aspect/placement locks, tone, `maxHeadlineWords`, and lexical `restrictedWords`.
  - Versioned persistence (`BrandKit` + `BrandDNAVersion`) tied to scenes, copy documents, and campaigns.
  - Explainable rule-based compliance engine verifying WCAG contrast ratios (`contrast_ratio`), unapproved hex values, restricted lexicon terms (`find_restricted_terms`), missing logo slots, and bounding-box collisions, with automated quick-fix endpoint (`POST /api/v1/scenes/{id}/fix-quality`).
- **Original Contribution vs. Third-Party:** Original rule taxonomy, deterministic contrast/lexicon checks, and auto-remediation handlers; zero ML hype or external proprietary API dependencies.
- **Technical Limitations:** Static rule validation (`WCAG`, lexicon, geometry, palette) — does not perform perceptual computer-vision logo distortion detection or semantic legal trademark clearance.
- **Transferability Status:** 100% original clean-room code; transferable upon `CB-05` signature.

---

## 3. Creative Production Engine (Workflow DAG & Batch Automation)
- **Source Locations:** `engines/campaign/factory.py`, `engines/campaign/workflow_engine.py`, `engines/campaign/batch_engine.py`, `apps/api/app/api/v1/endpoints/{campaigns,workflows,batch}.py`.
- **Verified Capabilities:**
  - Persistent 7-step production DAG (`WORKFLOW_DAG_STEPS` in `WorkflowRun`) coordinating brief intake, BrandDNA lookup, copy creation, multi-ratio scene composition, QualityGate scoring, rendering, and ZIP manifest bundling.
  - Verified step-level fault simulation & resumption (`POST /api/v1/workflows/{id}/retry`) + run cancellation (`cancel`).
  - CSV/JSON template substitution (`execute_batch_generation` in `BatchJob`/`BatchItem`) outputting per-row PNG/SVG + complete bundle ZIP (`3/3` succeeded in `620.0 ms` live test `2026-12-16`).
- **Technical Limitations:** Multi-item batch & campaign rendering executes synchronously inside FastAPI async request handlers (works smoothly for 3–25 items on local workstation, but requires migration to distributed Celery/Redis workers in multi-tenant cloud production).
- **Transferability Status:** 100% clean-room Python + SQLAlchemy; transferable upon `CB-05` signature.

---

## 4. AI Provider Architecture (`ProviderRegistry`)
- **Source Locations:** `engines/intelligence/provider_registry.py` (`PROMPT_VERSION = "v1.1.0"`), `engines/clipping/`, `apps/api/app/api/v1/endpoints/writing.py`.
- **Verified Capabilities:**
  - Unified adapter supporting `deterministic` rule-structured copy engine + live probe/invocation for local **Ollama** (`127.0.0.1:11434`), **BYOK** OpenAI-compatible endpoints (`AI_PROVIDER_API_KEY` + `AI_PROVIDER_BASE_URL`), and **Google Gemini** (`GEMINI_API_KEY` + `GEMINI_MODEL`).
  - Rejects placeholder secrets (`your-`, `replace-`, `changeme`, `< 16` chars), enforces explicit timeouts and single HTTP `429` retry, and raises `AIProviderUnavailableError` when requested cloud/local AI is offline unless caller explicitly opts into `allow_deterministic_fallback=True`.
  - **Honesty Verification (`2026-12-16`):** Live probe on `/api/v1/writing/providers/status` returned `{'prompt_version': 'v1.1.0', 'deterministic_rule_engine': True, 'ollama_local': False, 'byok_cloud': None, 'gemini': None}` — never disguises rule templates as neural generation.
- **Third-Party Terms:** Buyer deploying BYOK/Gemini supplies their own commercial API agreements (`OpenAI`, `Google`, etc.); local Ollama models carry upstream model weights licenses (`Llama`, `Mistral`, etc.).

---

## 5. Rendering & Media Engine
- **Source Locations:** `engines/rendering/creative_renderer.py`, `engines/rendering/audio/audio_processor.py`, `engines/rendering/utils/ffmpeg_base.py`, `engines/reframing/`, `apps/worker/`.
- **Verified Capabilities:**
  - Deterministic graphic pipeline: clean SVG serialization, OpenCV/NumPy high-resolution PNG/JPEG rasterization, pure-Python PDF 1.4 emission (`79,358` B verified), and SHA-256 checksummed ZIP packages.
  - Audio WAV pipeline (`audio_processor.py`): video-to-WAV stream extract, trim, dB gain, high-pass, normalize, fade-in/out, dual-track mixing, 64-bin JSON waveform peak generation (`1.5s` / `64` bins verified).
  - Centralized configurable media runtime (`FFMPEG_PATH`, `FFPROBE_PATH`, `MEDIA_REQUIRE_LGPL`, `MEDIA_ALLOW_GPL_CODECS`, codec capability probing, subprocess timeouts).
- **Third-Party & Licensing Constraints (`CB-01..CB-03`):** Relies on external `ffmpeg`/`ffprobe` CLI binaries (local dev machine runs GPLv3 `BtbN.FFmpeg.GPL`, excluded from RC ZIP; commercial build must supply LGPLv2.1+ FFmpeg), plus `opencv-python` and `PyAV` wheels with native media DLLs requiring counsel license check (`COMMERCIAL_LICENSE_REVIEW.md`).
