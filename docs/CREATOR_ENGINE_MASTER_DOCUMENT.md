# CREATOR ENGINE — Authoritative Product Master Document (`docs/CREATOR_ENGINE_MASTER_DOCUMENT.md`)

**Version:** `Creator Engine v1.0.0-RC.2` (`Internal Release Candidate`, Updated `2026-12-16`)  
**Owner:** UniEraX *(Standalone Build-to-Sell Technology Asset — Parent Company & Remaining Six Products Excluded)*  
**Additional Expenditure:** **`PKR 0`**  

---

## 1. Product Identity, Mission & Target Commercial Model
- **Product Identity:** Creator Engine — brand-governed creative automation software (`@creator-engine/*` packages, `apps/studio` React/TS UI, `apps/api` FastAPI REST backend, `apps/worker` async executor, `engines/*` pure domain modules). Instant white-label config via `DEFAULT_WHITE_LABEL_CONFIG`.
- **Mission & Use Case:** Provide DAM, Brand Portal, Creative Automation, MarTech, and Agency SaaS vendors with an owned, clean-room SceneGraph + BrandDNA + Workflow DAG + Motion/Media production engine eliminating per-seat SaaS fees and vendor lock-in.
- **Business Model:** Outright strategic IP & software acquisition (`Schedule A`), cleanly firewall-separated (`Schedule B`) from **UniEraX**, **Business OS**, **OneCity**, **Q-SAFE**, and **AIX-500**.

---

## 2. Architecture, Clean-Room Metrics & Core Technologies
- **Clean-Room Repository Footprint (`2026-12-16` Post-RC.2 Verified):** **`149` core application/engine files · `25,973 LOC`** (`Python 19,256`, `TSX 3,735`, `TS 1,315`, `SQL 628`, `JS 365`, `CSS 296`, `JSX 245`, `PS1 42`, `INI 40`, `Shell 38`, `HTML 13`), `0` `@hatch` refs across clean-room apps/engines/packages. Quarantined `apps/brand-studio/` (`21` files) & legacy UI (`apps/dashboard`, `apps/website`) remain separated.
- **API & Persistence Surface:** **`107` OpenAPI paths / `121` HTTP operations**; **`40` SQLAlchemy ORM tables / `41` migrated SQLite tables** (`alembic 0001..0004`, PostgreSQL-compatible dialect).
- **Startup & Local Evaluation URLs:** Single-command scripts [`scripts/start-local.ps1`](../scripts/start-local.ps1) (Windows) and [`scripts/start-local.sh`](../scripts/start-local.sh) (Linux/macOS) boot isolated SQLite + `127.0.0.1:8000` API + `127.0.0.1:3002` Clean-Room Studio UI.
- **Six Clean-Room Engines & Services (`v1.0.0-RC.2`):**
  1. **`SceneGraph v1.0`, Motion Keyframes & 5-Stage Reflow (`engines/reflow/`, `packages/scene-engine`, `engines/rendering/animation_exporter.py`):** Python/TS schema parity with optional `AnimationTrack` keyframes (`linear`, `easeIn`, `easeOut`, `easeInOut`, `bounceOut`), presets, `PLATFORM_SAFE_ZONES`, revision restore (`1:1`, `9:16`, `16:9`, `4:5`), and playable animated `WebM VP9` export.
  2. **`BrandDNA v1.0` & `QualityGate` (`engines/quality/`, `packages/brand-engine`):** Palette semantics, WCAG contrast auditing, lexical `restrictedWords` & `maxHeadlineWords` checks, safe-zone collision auto-fixes.
  3. **Creative Production & Image Studio (`engines/campaign/`, `engines/enhancement/image_studio.py`):** Stateful 7-step `WorkflowRun` DAG + CSV/JSON `BatchJob` + `Campaign Factory` + OpenCV deterministic Image Studio (`crop`, `resize`, `rotate`, `flip`, `brightness`, `contrast`, `saturation`, `filters`, `2x Lanczos`, `GrabCut matte`, `PNG`/`JPEG`/`WEBP` + SceneGraph bridge).
  4. **AI Provider Registry `v1.2.0` (`engines/intelligence/provider_registry.py`):** Session-only config (zero plaintext key persistence), connection probes, model discovery, error classification, SSE streaming, Creative Brief & Brand Voice synthesis across `deterministic`, local `Ollama`, `BYOK` OpenAI-compatible, and Google `Gemini`.
  5. **Media, Clipping & Analytics (`engines/rendering/`, `apps/api/.../clipping.py`, `/usage/analytics`):** SVG/PNG/JPEG/WEBP/PDF/ZIP rendering, WAV mastering & 96-bin waveforms, multi-clip `9:16` timeline & batch clipping ZIPs + `.srt`, real SQL productivity telemetry & CSV export, and [`docker/Dockerfile.lgpl-ffmpeg`](../docker/Dockerfile.lgpl-ffmpeg).
  6. **Modular AI Video & Publishing Providers (`engines/intelligence/video_gen_registry.py`, `apps/api/.../publishing.py`):** Fail-closed (`503`) `ComfyUI`/`Veo`/`Runway`/`Luma` job registry and persisted `SocialAccount` / `PublishingPost` calendar + platform validators + `.ics` export requiring genuine OAuth before live posting.

---

## 3. Verified Studio Summary (`12` Live Clean-Room + `1` MVP Live / `2` Modular Unconfigured Offline)
- **Fully Functional (`12`):** `Design Studio`, `Brand Studio`, `Campaign Studio`, `Writing & AI Hub`, `Asset Library`, `Image Studio`, `Video Studio` (`WebM`, `CB-01` LGPL runtime req.), `Audio Studio` (`WAV` + waveforms), `Smart Clipping Studio`, `Creator Analytics`, `AI Automation` (`Workflows` + `Batch`), `Collaboration & Review`.
- **MVP Functional (`1`):** `Animation Studio MVP` (preset keyframes, timeline play/scrub preview, real `WebM VP9` export).
- **Modular Infrastructure Only / Unconfigured Offline (`2`):** `AI Video Generation` (`503` without local ComfyUI weights/API key) and `Social Publishing Calendar` (calendar/validation/ICS work live; external OAuth publish strictly `503` without connected tokens).
*(Full per-studio audit & live UI proofs reside in [FINAL_FUNCTIONALITY_MATRIX.md](FINAL_FUNCTIONALITY_MATRIX.md); verified runtime metrics & updated engineering score **`87.5 / 100`** reside in [FINAL_ENGINEERING_REPORT.md](FINAL_ENGINEERING_REPORT.md); IP, valuation & pipeline status reside in [FINAL_COMMERCIAL_READINESS.md](FINAL_COMMERCIAL_READINESS.md); open `P0/P1/P2` blockers reside in [REMAINING_BLOCKERS.md](REMAINING_BLOCKERS.md).)*
