# CREATOR ENGINE — 30-DAY ZERO-COST IMPLEMENTATION PLAN

**Document Version:** 1.0  
**Date:** December 7, 2026  
**Status:** Planning Only — Do NOT Begin Implementation Until Founder Approves  
**Budget:** Strictly **PKR 0** Additional Cash Expenditure  
**Target Workstation:** Intel Core i5-8350U (4C/8T), 8 GB RAM, Intel UHD 620, 51 GB free SSD, Windows 11

---

## 1. Zero-Cost Hardware & Execution Guardrails

1. **Memory Budget Management (8 GB Total RAM):**
   - Never run Vite dev servers (`dashboard`, `website`, `studio`), Playwright batch workers, and `faster-whisper` simultaneously while heavy browser tabs are open. Build static bundles (`vite build`) or run `MAX_CONCURRENT_JOBS=1` for Whisper/Playwright tasks.
   - Use **`tiny.en` (`int8`)** for `faster-whisper` (pre-cached once offline in `~/.cache/huggingface`) instead of `base`/`medium` models.
   - Keep `Playwright` headless Chromium pool capped at **1 browser instance / 1 context** reusing a single warm render page (`<250 MB` RAM).
2. **Free Tooling Stack Only (PKR 0):**
   - Local Git + private GitHub repository (`$0`), SQLite WAL + Docker Desktop / Postgres 16 container for RLS testing (`$0`), Python 3.14 + Node 24 (`$0`), LGPL FFmpeg build with `libopenh264` (`$0`), OpenCV + PySceneDetect (`$0`), Playwright (`$0`), `pytest` + `vitest` (`$0`).
   - Zero paid cloud hosting, zero paid LLM/image/video APIs, zero domain/SaaS purchases during the 30-day build.

---

## 2. Day-by-Day 30-Day Execution Roadmap

### Week 1: Hygiene, Security Remediation & Brand Studio Recovery (Days 1–7)
*Goal: Clean IP foundation, passing TypeScript/boot on Brand Studio, zero Critical/High security vulnerabilities.*

- **Day 1 — Git Provenance & Repo Cleanup:**
  - Initialize clean `.git` repository (`main` branch); enforce `.gitignore` excluding `.env`, `storage/`, `*.db`, `node_modules/`.
  - Quarantine/archive dead Phase 01 duplicates (`apps/api/api/`, `apps/api/core/`, `apps/api/main.py`) and leftover test artifacts in `storage/`; remove hardcoded Unsplash URLs (`projects.py` & dashboard) and `apps/api/requirements.txt` gaps (`faster-whisper`, `scenedetect`, `opencv-python`, `httpx`, `argon2-cffi`, `python-dotenv`, `playwright`).
- **Day 2 — Recover `apps/brand-studio` Junction & TypeScript:**
  - Remove broken Windows NTFS junction `apps/brand-studio/node_modules/@hatch/space-sdk`; rename `@hatch/space-sdk` -> `@creator-engine/runtime-sdk` via TS `paths` + Vite alias.
  - Fix all `TS2307`/`TS7006`/`TS18046` errors so `npm run typecheck` exits `0` and `apps/brand-studio` boots cleanly in isolation.
- **Day 3 — Critical Auth Fix (`apps/api`):**
  - Implement Argon2id password hashing (`password_hash` column), remove passwordless `/auth/login`, delete `verify_signature: False` and `AUTH_ALLOW_LOCAL_DEV_BYPASS`, implement DB-backed refresh tokens + real `/auth/logout`, enforce startup `SECRET_KEY` length guard.
- **Day 4 — Close IDORs, Upload & Path Vulnerabilities:**
  - Secure all 10 `/clipping/*` endpoints with `get_current_user` + `get_user_workspace_role` (and fix `approve_candidate` FK bug).
  - Enforce upload magic-byte verification, `project_id`/`folder_id` workspace checks, `realpath` storage containment, `Content-Disposition` sanitization, `/notifications/` `or_` import fix, and real `UsageEvent` tracking.
- **Day 5 — Brand Studio Security Hardening (Interim) & Frontend Auth Fix:**
  - Protect `apps/brand-studio` `/actions` with Bearer JWT and remove `"Acting as"` self-asserted `memberId`; replace public `/blobs` static serve with authenticated endpoint; fix CSV formula escaping in `csvEsc()`.
  - Remove mock user auto-login from `AuthContext.jsx` and quarantine the 10 static mock studios behind dev feature flag.
- **Day 6 — Fix Existing Video Studio Bugs & Whisper Fallback:**
  - Delete `DeterministicFallbackProvider` fake transcript (fail explicitly + pre-cache `tiny.en` + fix temp WAV race + remove `builtins.open` monkey-patch).
  - Add `apiClient.put`, Vite `/api/v1` proxy, fix `VideoEditor.jsx` modal props, upgrade `react-router-dom` (`npm audit` = 0 high/critical).
- **Day 7 — Week 1 Verification Gate:**
  - Run automated security regression suite (forged JWT -> 401, wrong password -> 401, cross-tenant IDOR -> 403, public blob -> 401, `npm audit` clean) and confirm Brand Studio + Video API both pass baseline tests.

### Week 2: System Unification, LGPL Compliance & Worker Isolation (Days 8–14)
*Goal: One backend, one unified database schema, out-of-process worker, LGPL-clean FFmpeg, zero UniEraX coupling.*

- **Day 8 — Unified SQLAlchemy + Alembic Schema:**
  - Merge `brand-studio/server/src/schema.ts` tables (`brand_kits`, `brand_versions`, `campaigns`, `deliverables`, `revisions`, `reviews`, `review_comments`, `export_records`, `api_keys`) into `apps/api/app/models/` with unified `assets` table and `PRAGMA foreign_keys = ON`.
  - Generate clean Alembic baseline (`database/alembic/`) + fix PostgreSQL RLS policies (`002_rls_policies.sql` equivalent).
- **Day 9 — Port Brand Studio Actions to FastAPI `/api/v1`:**
  - Implement FastAPI routers for `/brands`, `/campaigns`, `/deliverables`, `/revisions`, `/reviews` (storing `token_hash`), and `/assets` (unified image + video DAM).
- **Day 10 — Out-of-Process Worker & Atomic Job Queue:**
  - Decouple `worker_service` out of `apps/api/app/main.py` lifespan into standalone `apps/worker/main.py`.
  - Add atomic SQLite `BEGIN IMMEDIATE` / Postgres `FOR UPDATE SKIP LOCKED` job claiming, `job_attempts` retry logging, throttled progress writes (`500ms`), and subprocess cancellation (`SIGTERM`).
- **Day 11 — LGPL FFmpeg Refactor & IP Decoupling:**
  - Refactor `engines/rendering/` to remove hardcoded `BtbN.FFmpeg.GPL` path and default to LGPL-compatible `libopenh264` (configurable via `VIDEO_ENCODER`).
  - Extract all `"UniEraX"` / personal names/emails into `config/brand.example.json` + env vars; update `THIRD_PARTY_NOTICES.md`.
- **Day 12 — Unified Frontend Shell (`apps/studio`):**
  - Consolidate Brand Studio React 19 UI and working Video/Clipping views into `apps/studio` with `React.lazy` code splitting (`<250 KB` initial chunk), unified Light/Dark CSS tokens (fixing black-on-black hero), mobile drawer navigation, and accessible `<Dialog>` modals.
- **Day 13 — White-Label API Keys & Webhooks:**
  - Implement scoped `api_keys` (`ce_live_*`) authentication and HMAC-SHA256 webhook dispatcher (`render.completed`, `campaign.exported`, `review.decided`).
- **Day 14 — Week 2 Verification Gate:**
  - Verify single login -> Brand Kit -> Asset Upload -> Video Pipeline -> Review Link end-to-end against one unified DB with standalone worker process.

### Week 3: Proprietary Engines #1–#4 (Days 15–22)
*Goal: Build the genuine technical differentiation — Scene Graph, Cross-Format Reflow, Active Video Reframe, Kinetic Captions, Quality Gate.*

- **Day 15 — `packages/scene-engine`: `SceneGraph v1.0` & `BrandDNA v1.0`:**
  - Define shared TypeScript schemas/validators for `SceneGraph v1.0` (semantic `role`, `priority`, `constraints`, `$dna.*` tokens) and `BrandDNA v1.0` (WCAG pairs, clear-space, restricted words, safe zones).
- **Day 16–17 — Deterministic Cross-Format Reflow Solver (`@creator-engine/scene-reflow`):**
  - Implement the 5-stage solver (safe-zone partitioning, macro-layout archetypes, aspect-preserving media/logo placement, binary-search font-fit, collision resolution + WCAG auto-contrast scrim repair) across `1:1`, `4:5`, `9:16`, `16:9`, `1.91:1`.
- **Day 18 — Upgrade `DesignStudio` Editor UX:**
  - Add on-canvas resize & rotation drag handles, snap/alignment tools, keyboard shortcuts (`Delete`, `Ctrl+Z`, arrow nudge), live Multi-Format Reflow preview strip, and JPEG/SVG export alongside PNG.
- **Day 19 — Real Active-Subject Video Reframe (`engines/reframing/`):**
  - Implement OpenCV sampled face/saliency tracker (`N=5` frames) + `PySceneDetect` cut-reset + EMA smoothing + deadband hysteresis -> dynamic FFmpeg `crop` filtergraph -> `1080x1920` MP4.
- **Day 20 — Word-Level Kinetic Caption Engine (`engines/captions/`):**
  - Implement ASS subtitle generator using `faster-whisper` word timestamps + Brand DNA font/highlight color + platform bottom safe-zone margins -> FFmpeg burn-in (`engines/rendering/`).
- **Day 21 — Automated Creative Quality Gate (`QualityGate v1.0`):**
  - Implement `QG-01`..`QG-07` (IoU collision, bounds, platform safe zones, text overflow, WCAG contrast, Brand DNA compliance, PNG IHDR + FFprobe stream verification).
- **Day 22 — Week 3 Verification Gate:**
  - Run unit tests on Reflow Solver, Active Video Reframe, Caption Burn-in, and Quality Gate; verify zero overlapping layers and zero broken aspect ratios.

### Week 4: Campaign Factory, Headless Batch Renderer, SDK, Docker & Benchmarks (Days 23–30)
*Goal: Complete end-to-end One-Click Campaign Factory, `@creator-engine/sdk`, Docker packaging, and reproducible buyer benchmarks.*

- **Day 23 — Integrated One-Click Campaign Factory (`engines/brand_factory/`):**
  - Connect `CampaignBrief` -> multi-channel `SceneGraph v1.0` generation + copy scaffolds (respecting `tone`, `language`, `restricted_words`) + optional `MasterVideo` AI clipping/reframe/captions into one unified workflow.
  - Add pluggable `IntelligenceProvider` (`deterministic` Tier 0 default, `local_ai` Ollama fix respecting `is_highlight: false`, `byok_cloud` interface).
- **Day 24 — Headless Server Batch Renderer (Playwright + FFmpeg):**
  - Build Playwright Chromium single-page warm renderer consuming `packages/scene-engine` to render PNG/JPEG deliverables server-side with SHA-256 idempotent caching + per-item retry isolation + Campaign ZIP (`manifest.json`, formula-safe CSVs, PNGs, MP4s).
- **Day 25 — `@creator-engine/sdk`, Embeddable Editor & MCP Server:**
  - Package `@creator-engine/sdk` TypeScript client + `/embed/editor` `postMessage` iframe integration + `apps/mcp-server` tool endpoints + sample integration demo app.
- **Day 26 — Docker Self-Hosted Packaging & PostgreSQL RLS Verification:**
  - Write `infrastructure/{Dockerfile.api,Dockerfile.worker,Dockerfile.studio,docker-compose.yml}` using LGPL FFmpeg; run Postgres RLS isolation test suite against local Postgres container (if Docker installed) + SQLite full suite.
- **Day 27 — Reproducible Benchmark Suite (`tests/benchmarks/`):**
  - Execute `BM-1` (200 scenes x 5 formats = 1,000 reflowed outputs), `BM-2` (100 adversarial Quality Gate tests), `BM-3` (10 multi-shot videos active reframe vs static crop), and `BM-4` (10-deliverable batch campaign wall time & `$0` cost). Record exact measured logs.
- **Day 28 — Rewrite Documentation & Align Showcase App:**
  - Rewrite `README.md`, `docs/API-REFERENCE.md` (export real OpenAPI 3.1), `docs/SDK-GUIDE.md`, `docs/ARCHITECTURE.md`, `THIRD_PARTY_NOTICES.md`, and `SBOM.cdx.json`; strip inflated claims from `apps/showcase`.
- **Day 29 — Full E2E Playwright Test & Clean-Room Audit:**
  - Run full automated E2E suite (Auth -> Brand DNA -> Upload Video -> Brief -> One-Click Campaign Factory -> Quality Gate -> Batch Render -> Review Approval -> ZIP Download -> SDK API call) + security scan.
- **Day 30 — Buyer Data Room & Handover Package Assembly:**
  - Tag release `v1.0.0-acq-mvp`, assemble benchmark report, SBOM, architecture diagrams, and live demo video walkthrough recorded locally.

---

## 3. Scope Separation: 30-Day Acquisition MVP vs. Post-30-Day Expansion

| Included in 30-Day Acquisition MVP (PKR 0) | Explicitly Deferred (Post-30-Day / Acquirer Owned) |
| :--- | :--- |
| Unified FastAPI + Out-of-Process Worker + Unified DB | Multi-region Kubernetes auto-scaling & S3/CloudFront ops |
| Universal `SceneGraph v1.0` & `BrandDNA v1.0` | Full multi-track NLE keyframes, transitions, effects |
| Deterministic Cross-Format Reflow Solver (5 ratios) | Standalone Audio Studio & AI voice cloning |
| OpenCV + PySceneDetect Active Video Reframe + ASS Captions | Local SDXL/Flux/Video diffusion generation (requires GPU) |
| Integrated Campaign Factory + Playwright/FFmpeg Batch Render + ZIP | Live Meta/TikTok/YouTube OAuth auto-publishing |
| `QualityGate v1.0` + SHA-256 Provenance Approvals | Stripe billing, subscription metering & Super Admin |
| `@creator-engine/sdk` + Embeddable Editor + MCP + Docker | Real-time CRDT multiplayer canvas collaboration |

---

## 4. Technical, Legal, Licensing & Hardware Blockers

1. **Legal/IP (Requires Founder Legal Action Outside Code):** Hatch Terms-of-Service IP verification archive, formal founder IP assignment / guardian co-signature documentation if applicable for international M&A escrow settlement.
2. **Licensing:** Must swap local GPLv3 FFmpeg binary for LGPL (`libopenh264`) before any commercial distribution.
3. **Hardware:** 8 GB RAM limits concurrent video/Playwright execution (`MAX_CONCURRENT_JOBS=1` recommended during batch runs); generative diffusion models cannot run locally.
4. **Pilot Validation:** After Day 30 at PKR 0, acquiring companies will still expect 2–3 external pilot integrations (which can run via self-hosted Docker on a pilot partner's own infra at zero cash cost to the founder).
