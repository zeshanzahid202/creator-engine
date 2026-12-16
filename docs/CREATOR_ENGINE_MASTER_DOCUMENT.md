# CREATOR ENGINE — Authoritative Product Master Document (`docs/CREATOR_ENGINE_MASTER_DOCUMENT.md`)

**Version:** `Creator Engine v1.1.0-RC.3` (`Internal Release Candidate — OSS Expansion`, Updated `2026-12-16`)  
**Owner:** UniEraX *(Standalone Build-to-Sell Technology Asset — Parent Company & Remaining Six Products Excluded)*  
**Additional Expenditure:** **`PKR 0`**  

---

## 1. Product Identity, Mission & Target Commercial Model
- **Product Identity:** Creator Engine — brand-governed creative automation software (`@creator-engine/*` packages, `apps/studio` React/TS UI enhanced with `konva@10.14.0`, `wavesurfer.js@8.1.2`, `marked@18.4.2`, and MIT utilities from `Augani/openreel-video`, `apps/api` FastAPI REST backend, `apps/worker` async executor, `engines/*` pure domain modules). Instant white-label config via `DEFAULT_WHITE_LABEL_CONFIG`.
- **Mission & Use Case:** Provide DAM, Brand Portal, Creative Automation, MarTech, and Agency SaaS vendors with an owned, clean-room SceneGraph + BrandDNA + Workflow DAG + Motion/Media production engine eliminating per-seat SaaS fees and vendor lock-in.
- **Business Model:** Outright strategic IP & software acquisition (`Schedule A`), cleanly firewall-separated (`Schedule B`) from **UniEraX**, **Business OS**, **OneCity**, **Q-SAFE**, and **AIX-500**.

---

## 2. Architecture, Clean-Room Metrics & Core Technologies
- **Clean-Room Repository Footprint (`2026-12-16` Post-RC.3 Verified):** **`146` clean-room deliverable files · `27,303 LOC`** (`Python 19,706`, `TSX 4,828`, `TS 1,503`, `SQL 628`, `CSS 296`, `JS 209`, `PS1 42`, `INI 40`, `SH 38`, `HTML 13`), `0` `@hatch` refs across clean-room apps/engines/packages. Quarantined `apps/brand-studio/` (`21` files) & legacy UI (`apps/dashboard`, `apps/website`) remain separated.
- **API & Persistence Surface:** **`109` OpenAPI paths / `123` HTTP operations**; **`40` SQLAlchemy ORM tables / `41` migrated SQLite tables** (`alembic 0001..0004`, PostgreSQL-compatible dialect).
- **Startup & Local Evaluation URLs:** Single-command scripts [`scripts/start-local.ps1`](../scripts/start-local.ps1) (Windows) and [`scripts/start-local.sh`](../scripts/start-local.sh) (Linux/macOS) boot isolated SQLite + `127.0.0.1:8000` API + `127.0.0.1:3002` Clean-Room Studio UI.
- **Six Clean-Room Engines & OSS-Enhanced Capabilities (`v1.1.0-RC.3`):**
  1. **`SceneGraph v1.0`, Interactive Konva Stage & 5-Stage Reflow (`engines/reflow/`, `packages/scene-engine`, `KonvaSceneStage.tsx`):** Python/TS schema parity with optional `AnimationTrack` keyframes (`linear`, `easeIn`, `easeOut`, `easeInOut`, `bounceOut`), `konva@10.14.0` interactive drag/resize/rotate + zoom (`50%–150%`) + custom canvas dimensions, OpenReel MIT object/grid smart snap guides (`snappingAndTimeline.ts`), `PLATFORM_SAFE_ZONES`, revision restore (`1:1`, `9:16`, `16:9`, `4:5`), and playable animated `WebM VP9` export.
  2. **`BrandDNA v1.0` & `QualityGate` (`engines/quality/`, `packages/brand-engine`):** Palette semantics, WCAG contrast auditing, lexical `restrictedWords` & `maxHeadlineWords` checks, safe-zone collision auto-fixes.
  3. **Creative Production, Image Studio & Multi-Clip Video/Audio (`engines/campaign/`, `engines/enhancement/image_studio.py`, `WaveSurferPanel.tsx`, `video_composer.py`):** Stateful 7-step `WorkflowRun` DAG + CSV/JSON `BatchJob` + `Campaign Factory` + OpenCV deterministic Image Studio + `wavesurfer.js@8.1.2` waveform region editor (`/api/v1/audio/stream/{id}` + browser `MediaRecorder` voice-over capture) + multi-clip split-at-playhead timeline with per-clip speed (`0.5x–2.0x`) & FFmpeg `xfade` transitions (`fade`/`wipeleft`/`wiperight`/`slideleft`).
  4. **AI Provider Registry `v1.2.0`, Centralized Creative AI Assistant & Rich-Text Markdown (`engines/intelligence/provider_registry.py`, `engines/intelligence/creative_assistant.py`, `AssistantDrawer.tsx`):** Rule-bounded Creative AI Assistant (`POST /api/v1/writing/assistant`) linking BrandDNA/QualityGate audits, confirmed SceneGraph reflow, confirmed Campaign Factory deliverables, copy persistence, and fail-closed external publishing blocks + `marked@18.4.2` live sanitized Markdown editor & `.md`/`.html`/`.txt` exports.
  5. **Media, Clipping & Analytics (`engines/rendering/`, `apps/api/.../clipping.py`, `/usage/analytics`):** SVG/PNG/JPEG/WEBP/PDF/ZIP rendering, WAV mastering & waveforms, batch clipping ZIPs + `.srt`, real SQL productivity telemetry & CSV export, and [`docker/Dockerfile.lgpl-ffmpeg`](../docker/Dockerfile.lgpl-ffmpeg).
  6. **Modular AI Video & Publishing Providers (`engines/intelligence/video_gen_registry.py`, `apps/api/.../publishing.py`):** Fail-closed (`503`) `ComfyUI`/`Veo`/`Runway`/`Luma` job registry and persisted `SocialAccount` / `PublishingPost` calendar + platform validators + `.ics` export requiring genuine OAuth before live posting.

---

## 3. Verified Studio Summary (`12` Live Clean-Room + `1` MVP Live / `2` Modular Unconfigured Offline)
- **Fully Functional (`12`):** `Design Studio` (`Konva` + Snapping + SVG), `Brand Studio`, `Campaign Studio`, `Writing & AI Hub` (`marked` + `AI Assistant`), `Asset Library`, `Image Studio`, `Video Studio` (Multi-clip split/speed/transitions `WebM`, `CB-01` LGPL req.), `Audio Studio` (`WaveSurfer.js` + mic capture + `WAV`), `Smart Clipping Studio`, `Creator Analytics`, `AI Automation` (`Workflows` + `Batch`), `Collaboration & Review`.
- **MVP Functional (`1`):** `Animation Studio MVP` (preset keyframes, timeline play/scrub preview, real `WebM VP9` export).
- **Modular Infrastructure Only / Unconfigured Offline (`2`):** `AI Video Generation` (`503` without local ComfyUI weights/API key) and `Social Publishing Calendar` (calendar/validation/ICS work live; external OAuth publish strictly `503` without connected tokens).
*(Full per-studio audit & live UI proofs reside in [FINAL_FUNCTIONALITY_MATRIX.md](FINAL_FUNCTIONALITY_MATRIX.md); verified runtime metrics & updated engineering score **`89.5 / 100`** reside in [FINAL_ENGINEERING_REPORT.md](FINAL_ENGINEERING_REPORT.md); IP, valuation & pipeline status reside in [FINAL_COMMERCIAL_READINESS.md](FINAL_COMMERCIAL_READINESS.md); open `P0/P1/P2` blockers reside in [REMAINING_BLOCKERS.md](REMAINING_BLOCKERS.md).)*
