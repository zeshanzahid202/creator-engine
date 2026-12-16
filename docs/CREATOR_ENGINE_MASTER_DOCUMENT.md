# CREATOR ENGINE — Authoritative Product Master Document (`docs/CREATOR_ENGINE_MASTER_DOCUMENT.md`)

**Version:** `Creator Engine v1.0.0-RC.1` (`Internal Release Candidate`, Final Audit `2026-12-16`)  
**Owner:** UniEraX *(Standalone Build-to-Sell Technology Asset — Parent Company & Remaining Six Products Excluded)*  
**Additional Expenditure:** **`PKR 0`**  

---

## 1. Product Identity, Mission & Target Commercial Model
- **Product Identity:** Creator Engine — brand-governed creative automation software (`@creator-engine/*` packages, `apps/studio` React/TS UI, `apps/api` FastAPI REST backend, `apps/worker` async executor, `engines/*` pure domain modules). Instant white-label config via `DEFAULT_WHITE_LABEL_CONFIG`.
- **Mission & Use Case:** Provide DAM, Brand Portal, Creative Automation, MarTech, and Agency SaaS vendors with an owned, clean-room SceneGraph + BrandDNA + Workflow DAG production engine eliminating per-seat SaaS fees and vendor lock-in.
- **Business Model:** Outright strategic IP & software acquisition (`Schedule A`), cleanly firewall-separated (`Schedule B`) from **UniEraX**, **Business OS**, **OneCity**, **Q-SAFE**, and **AIX-500**.

---

## 2. Architecture, Clean-Room Metrics & Core Technologies
- **Clean-Room Repository Footprint (`2026-12-16` Post-Fix Verified):** **`150` core source files · `25,143 LOC`** (`Python 19,773`, `TSX 2,579`, `TS 1,140`, `SQL 628`, `JS 365`, `CSS 281`, `JSX 245`, `PS1 42`, `INI 40`, `Shell 38`, `HTML 12`). Excluded legacy UI (`apps/dashboard`, `apps/website`: `58` files) & quarantined Hatch sandbox (`apps/brand-studio`: `21` files).
- **API & Persistence Surface:** **`80` OpenAPI paths / `92` HTTP operations**; **`38` SQLAlchemy ORM tables / `39` migrated SQLite tables** (`alembic 0001..0003`, PostgreSQL-compatible dialect).
- **Startup & Local Evaluation URLs:** Single-command scripts [`scripts/start-local.ps1`](../scripts/start-local.ps1) (Windows) and [`scripts/start-local.sh`](../scripts/start-local.sh) (Linux/macOS) boot isolated SQLite + `127.0.0.1:8000` API + `127.0.0.1:3002` Clean-Room Studio UI.
- **Five Proprietary Clean-Room Engines:**
  1. **`SceneGraph v1.0` & 5-Stage Reflow (`engines/reflow/`, `packages/scene-engine`):** Python/TS schema parity, affine geometry, `$dna.*` token bindings, `PLATFORM_SAFE_ZONES`, SHA-256 scene hash, revision restore (`1:1`, `9:16`, `16:9`, `4:5`).
  2. **`BrandDNA v1.0` & `QualityGate` (`engines/quality/`, `packages/brand-engine`):** Palette semantics, WCAG contrast auditing, lexical `restrictedWords` & `maxHeadlineWords` checks, safe-zone collision fixes.
  3. **Creative Production Engine (`engines/campaign/`):** Stateful 7-step `WorkflowRun` DAG (`retry-from-step`, cancel) + CSV/JSON `BatchJob` variable substitution + `Campaign Factory` ZIP bundling.
  4. **AI Provider Registry (`engines/intelligence/provider_registry.py`):** Unified `PROMPT_VERSION = "v1.1.0"` adapter for offline `deterministic` engine, local `Ollama`, `BYOK` OpenAI-compatible, and Google `Gemini` — never fabricates neural outputs when external providers are offline.
  5. **Rendering & Media Engine (`engines/rendering/`):** XML-escaped SVG, OpenCV/NumPy PNG/JPEG (`7.01 MB` traced RAM peak), pure-Python PDF 1.4, SHA-256 ZIP packs, WAV extraction/gain/high-pass/normalize/fade/mix + 96-bin waveforms, and async FFmpeg `WebM` VP9/Opus composition & `9:16` reframe (`MEDIA_REQUIRE_LGPL=true`).

---

## 3. Verified Studio Summary (`9` Live Clean-Room / `3` Partial / `3` Not Implemented)
- **Fully Functional (`9`):** `Design Studio`, `Brand Studio`, `Campaign Studio`, `Writing Studio`, `Asset Library`, `Video Studio` (`WebM`, `CB-01` LGPL runtime req.), `Audio Studio` (`WAV` + waveforms), `AI Automation` (`Workflows` + `Batch`), `Collaboration & Review`.
- **Partially Functional (`3`):** `Image Studio` (OpenCV/PIL backend ops without brush UI), `Smart Clipping Studio` (hardened `/api/v1/clipping/*` API only), `Creator Analytics` (`UsageEvent` counters vs legacy mocks).
- **Not Implemented (`3`):** `AI Video Generation`, `Animation Studio`, `Publishing Studio` (`OAuth` social auto-posting absent).
*(Full per-studio audit & live UI proofs reside in [FINAL_FUNCTIONALITY_MATRIX.md](FINAL_FUNCTIONALITY_MATRIX.md); verified runtime metrics & engineering completion score **`78.5 / 100`** reside in [FINAL_ENGINEERING_REPORT.md](FINAL_ENGINEERING_REPORT.md); IP, valuation & pipeline status reside in [FINAL_COMMERCIAL_READINESS.md](FINAL_COMMERCIAL_READINESS.md); open `P0/P1/P2` blockers reside in [REMAINING_BLOCKERS.md](REMAINING_BLOCKERS.md).)*
