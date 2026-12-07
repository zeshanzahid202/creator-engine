# CREATOR ENGINE — UNIFIED TECHNICAL ARCHITECTURE SPECIFICATION

**Document Version:** 1.0 (Post-Audit Unification Blueprint)  
**Date:** December 7, 2026  
**Status:** Planning Only — Pending Founder Approval  
**Grounded In:** [CREATOR_ENGINE_MASTER_AUDIT_REPORT.md](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_MASTER_AUDIT_REPORT.md)

---

## 1. Architectural Unification Strategy

### 1.1 Solving the Dual-Silo Problem
Currently, the codebase maintains two incompatible applications:
1. **Silo 1 (Python/React 18):** `apps/api` (FastAPI, SQLAlchemy, `storage/unierax.db`), `apps/worker`, `engines/`, `apps/dashboard` (15 pages, 10 mock), `apps/website`.
2. **Silo 2 (Node/React 19):** `apps/brand-studio` (Express 5, Drizzle, `node:sqlite`, `app.db`, `@hatch/space-sdk` shim).

**Target Unified Architecture:**  
Consolidate onto **ONE backend (`apps/api` FastAPI)**, **ONE out-of-process media/render worker (`apps/worker`)**, **ONE database schema (SQLite WAL for PKR 0 local dev / PostgreSQL 16+ for production)**, and **ONE primary Studio UI (`apps/studio`)** + **SDK packages (`packages/sdk`, `packages/scene-engine`)**.

Why FastAPI + Python as the unified backend core instead of keeping both Express and FastAPI?
- All working video/AI/CV engines (`FFmpeg` subprocess orchestration, `faster-whisper`, `PySceneDetect`, `OpenCV`, and installed `Playwright` 1.60.0) already execute in Python.
- Keeping two separate servers, two ORMs, and two SQLite databases creates synchronization bugs, double auth surfaces, and immediate buyer rejection during M&A diligence.
- TypeScript remains the language for the **Scene Graph & Cross-Format Reflow SDK** (`packages/scene-engine`, shared across the browser Canvas editor and headless Playwright/Node execution) and **`@creator-engine/sdk`**.

### 1.2 Target Repository Layout

```text
creator-engine/                         # Clean standalone Git repository (decoupled from UniEraX)
├── apps/
│   ├── api/                            # Unified FastAPI REST + OpenAPI + Auth + SSE Gateway (:8000)
│   ├── worker/                         # Standalone out-of-process job worker (FFmpeg, Whisper, Playwright, OpenCV)
│   ├── studio/                         # Unified React 19 + Vite + Tailwind Studio (consolidated Brand Studio + working Video/Clipping)
│   ├── showcase/                       # Clean SDK / API & Product Demo landing (aligned website)
│   └── mcp-server/                     # Optional MCP wrapper exposing Brand DNA, Campaign & Render tools
├── packages/
│   ├── scene-engine/                   # Shared TS: SceneGraph v1, BrandDNA types, Cross-Format Reflow Solver, Quality Gate, Canvas2D renderer
│   ├── sdk/                            # Publishable @creator-engine/sdk (TypeScript REST client + Embeddable Editor loader)
│   └── ui/                             # Unified design system tokens (Light & Dark accessible)
├── engines/
│   ├── rendering/                      # Preserved FFmpeg wrappers (LGPL-clean profile + path guard)
│   ├── reframing/                      # NEW: OpenCV face/saliency tracker + PySceneDetect + EMA virtual camera
│   ├── captions/                       # NEW: Word-level ASS kinetic caption generator + FFmpeg burn-in
│   ├── transcription/                  # Hardened faster-whisper (NO fake fallback) + audio_extractor
│   ├── scene_analysis/                 # Preserved PySceneDetect + FFmpeg scene detector
│   ├── audio_analysis/                 # Preserved FFmpeg silencedetect + speech density
│   ├── clipping/                       # Preserved boundary refiner + IoU deduplicator + candidate generator
│   ├── intelligence/                   # Provider-agnostic AI interface (Deterministic / Ollama / BYOK)
│   └── brand_factory/                  # NEW: Server-side Brief->Campaign planner, Quality Gate (Python mirror/Playwright bridge), ZIP packager
├── database/
│   └── alembic/                        # Single unified Alembic migration chain (SQLite + PostgreSQL compatible)
├── infrastructure/
│   ├── Dockerfile.api
│   ├── Dockerfile.worker
│   ├── Dockerfile.studio
│   └── docker-compose.yml              # One-command self-hosted deployment
├── config/
│   └── brand.example.json              # White-label product identity, default palette, issuer config
├── docs/                               # Rewritten, code-verified API, SDK, Architecture & Licensing docs
├── tests/                              # Unit, integration, security, RLS, Playwright E2E, and benchmark suites
└── THIRD_PARTY_NOTICES.md              # Verified SBOM & LGPL/MIT/Apache/BSD attributions
```

---

## 2. Recovery Plan for `apps/brand-studio` Broken Junction & Startup Errors

Before migrating `apps/brand-studio` modules into the unified stack, its immediate build/boot failures must be safely resolved so existing components can be verified and tested:

1. **Root Cause Identified in Audit:**
   - `apps/brand-studio/node_modules/@hatch/space-sdk` is a Windows NTFS Junction pointing to `C:\Users\muhmmad zeshan zahid\OneDrive\Desktop\UniEraX\03-UniEraX-Creator-Engine\apps\brand-studio\sdk` (an obsolete path from before folder relocation).
   - `apps/brand-studio/tsconfig.base.json` + `client`/`server` tsconfigs leave strict mode enabled without `@hatch/space-sdk` declaration resolution, causing `TS2307` (`Cannot find module '@hatch/space-sdk/client'`) and dozens of `TS7006` (`implicit any`) / `TS18046` (`unknown`) errors.
2. **Safe Recovery Procedure (When Implementation Is Approved):**
   - **Step A:** Remove the stale junction directory `apps/brand-studio/node_modules/@hatch/space-sdk` (`rmdir` on junction only, never deleting `sdk/` source).
   - **Step B:** Rename package `@hatch/space-sdk` in `apps/brand-studio/sdk/package.json` and all imports in `client/src/` and `server/src/` to `@creator-engine/runtime-sdk` (or resolve via TypeScript `paths` in `tsconfig.base.json` + Vite `resolve.alias`), eliminating reliance on npm NTFS junctions across OneDrive/Windows moves.
   - **Step C:** Add explicit TypeScript types (`ApiResponse` generic inference in `client/src/api.ts`, typed Drizzle row/action handler parameters in `server/src/actions.ts`, typed callbacks in `App.tsx`, `DesignStudio.tsx`, `Panels.tsx`) until `npm run typecheck` exits `0`.
   - **Step D:** Verify `apps/brand-studio` boots on `:4003` against an isolated DB before incrementally migrating its features into `apps/api` + `apps/studio`.

---

## 3. Unified Backend, Storage & Worker Architecture

### 3.1 API Gateway (`apps/api`)
- **Framework:** FastAPI + Pydantic v2 + `uvicorn` (API process ONLY — remove `worker_service.start()` from `app/main.py` lifespan!).
- **Configuration:** Load `.env` explicitly via `pydantic-settings` (`SettingsConfigDict(env_file=".env")`), fail-fast on startup if `APP_ENV=production` and `SECRET_KEY` is default/short (`<32` bytes) or `AUTH_ALLOW_LOCAL_DEV_BYPASS=True`.
- **Standardized Response & Error Envelope:** Consistent `{ "data": ..., "meta": { "request_id", "timestamp" } }` and `{ "error": { "code", "message" }, "request_id" }` matching OpenAPI 3.1 schemas.
- **Middleware:**
  - Strict CORS (`ALLOWED_ORIGINS` allowlist, no `*` with credentials).
  - UUID-validated `X-Request-ID` middleware.
  - Security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` except embeddable editor route with `frame-ancestors`, strict CSP).
  - Rate limiting (`slowapi` / in-memory token bucket for local single-node, Redis backend for multi-node).

### 3.2 Unified Out-of-Process Background Worker (`apps/worker`)
- **Process Isolation:** Runs via `python -m apps.worker.main --concurrency 1 --poll-interval 1.0` (separate OS process from FastAPI, preventing FFmpeg/Whisper CPU work from starving API/SSE threads).
- **Atomic Job Claiming:**
  - *SQLite:* `BEGIN IMMEDIATE` transaction selecting `status = 'queued'` ordered by `priority DESC, created_at ASC`, updating `status = 'processing'`, `locked_by = worker_id`, `locked_at = now`.
  - *PostgreSQL:* `SELECT ... FOR UPDATE SKIP LOCKED` (with optional Redis/RQ/ARQ queue adapter for multi-worker cloud deployments).
- **Subprocess Management & Cancellation:**
  - Registry mapping active `job_id -> subprocess.Popen/Process`. Calling `POST /api/v1/jobs/{id}/cancel` sets cancel flag/publishes cancellation; worker terminates active FFmpeg/Playwright/Whisper child process cleanly (`SIGTERM` -> `SIGKILL` after 3s).
- **Throttled Progress & Retry Policy:**
  - Throttle progress DB writes to max 1 update every `500ms` or `>=5%` delta (eliminating SQLite write contention caused by per-line `-progress pipe:1` async tasks).
  - Persist every attempt in `job_attempts` (currently dead table) with exponential backoff (up to 2 retries on transient errors, 0 retries on validation/corruption errors).
- **Headless Server PNG Renderer:**
  - Uses already-installed `playwright` (`1.60.0`) Chromium context pool (single warm page reusing `@creator-engine/scene-engine` renderer bundle) to render `SceneGraph v1.0` to deterministic PNG/JPEG bytes on the server, verified via PNG signature + IHDR + SHA-256.

### 3.3 Storage Abstraction (`StorageBackend`)
- Abstract interface with two implementations:
  1. `LocalStorageBackend`: Stores files under `MEDIA_STORAGE_ROOT/{workspace_id}/{category}/{asset_id}/{filename}`, enforcing `os.path.realpath()` containment + `os.path.sep` boundary checks. **Never exposed via unauthenticated static middleware (`express.static` / `StaticFiles` forbidden).** All reads pass through authenticated API routes or HMAC-signed short-lived download tokens.
  2. `S3StorageBackend` (interface ready for cloud buyer): Generates presigned PUT/GET URLs for AWS S3 / Cloudflare R2 / MinIO.

---

## 4. Unified Database Architecture (SQLite + PostgreSQL Compatible)

### 4.1 Schema Unification Decisions
Merge Silo 1 (`apps/api/app/models/`, 26 tables) and Silo 2 (`apps/brand-studio/server/src/schema.ts`, 13 tables) into **one SQLAlchemy 2.0 + Alembic schema** using portable types:
- Primary keys: `String(36)` UUIDv4 across **both** SQLite and PostgreSQL (or custom SQLAlchemy `GUID` type mapping to native `UUID` on Postgres and `CHAR(36)` on SQLite—eliminating the current `UUID` vs `VARCHAR(36)` mismatch!).
- SQLite connection hook: Always execute `PRAGMA foreign_keys = ON; PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 5000;` on every connection.
- Delete raw SQLite migration scripts (`scripts/migrate_phase3_db.py`, `scripts/migrate_phase4_db.py`) once unified Alembic migrations (`database/alembic/`) are active.

### 4.2 Unified Core Tables (20 Active Domain Tables)

| Domain | Tables | Key Changes From Audit |
| :--- | :--- | :--- |
| **Identity & Access** | `users` (`profiles` + `password_hash`), `workspaces`, `workspace_members`, `workspace_invitations`, `api_keys` | Adds `password_hash` (Argon2id), email-token invitations, and scoped workspace `api_keys` (`key_hash`, `scopes_json`). |
| **Brand DNA** | `brand_kits`, `brand_versions` | Migrates immutable `brand_versions` (`palette_json`, `fonts_json`, `voice_json`, `restricted_words_json`, `logo_asset_id`, `clear_space_ratio`, `disclaimers_json`, `version_no`) from `brand-studio`. |
| **Assets (Unified DAM)** | `assets` (replaces split `media_assets` + Brand Studio `assets`), `asset_folders` | Supports both `image/*` and `video/*`; stores `kind`, `mime`, `width`, `height`, `duration_seconds`, `fps`, `aspect_ratio`, `storage_key`, `thumb_key`, `proxy_key`, `rights_confirmed`, `license`, `sha256`. |
| **Campaign Factory** | `campaigns`, `deliverables`, `revisions` | Unified `campaigns` (`brand_version_id`, `source_asset_id`, `brief_json`, `status`) -> `deliverables` (`kind: design|copy|video`, `channel`, `preset`, `suggested_date`) -> immutable `revisions` (`scene_graph_json` / `copy_json` / `video_plan_json`, `content_hash`, `quality_report_json`, `version_no`). |
| **Approvals & Provenance** | `reviews`, `review_comments` | `reviews` stores `token_hash` (SHA-256, never plaintext token), `expires_at`, `approved_content_hash`, `decision`. |
| **AI Video & Rendering** | `processing_jobs`, `job_attempts`, `transcripts`, `transcript_segments`, `detected_scenes`, `clip_candidates`, `exports` | Fixes `transcripts.project_id` / `detected_scenes` / `clip_candidates` to `nullable=True` anchored on `workspace_id` + `asset_id`; adds `render_checksum` + `ihdr_verified` on `exports`. |
| **Audit & Metering** | `usage_events`, `audit_logs`, `webhooks`, `notifications` | Real `usage_events` recording (`render_ms`, `transcription_seconds`, `storage_bytes`) replacing fake `exp_count * 2.5` arithmetic; `audit_logs` populated on auth/brand/approval mutations. |

### 4.3 PostgreSQL RLS Fix
Replace broken `database/migrations/002_rls_policies.sql` with generated Alembic Postgres policies ensuring:
- **Every** tenant table enables RLS and has explicit `SELECT`, `INSERT`, `UPDATE`, `DELETE` policies tied to `current_setting('app.current_user_id', true)` / `auth.uid()`.
- Bootstrap deadlock on `workspace_members` resolved via `workspaces.owner_id = current_user_id` check on initial owner membership insert.

---

## 5. Unified Authentication & Authorization Architecture

- **Password Auth:** Argon2id hashing (`argon2-cffi` / `pwdlib`), minimum 10-character policy, timing-safe verification.
- **Session / Token Auth:**
  - Short-lived Access JWT (`15–60 min`, `HS256` signed with 256-bit `SECRET_KEY`, `aud="creator-engine-api"`, `iss=BRAND_ISSUER`) + Refresh token (`7 days`, stored as SHA-256 hash in DB so `/auth/logout` genuinely revokes sessions).
  - Optional external OIDC / Supabase RS256 JWKS verification mode (fetching JWKS public key, never checking service-role key prefix!).
- **API Key Auth (SDK / Automation):** `X-API-Key: ce_live_<prefix>_<secret>` verified via SHA-256 lookup -> resolves `workspace_id` + `scopes` (`brand:read`, `campaign:write`, `render:execute`, `asset:read`).
- **RBAC Matrix Enforcement:** Exact role hierarchy (`owner > director > designer > copywriter > reviewer > viewer`) checked via `require_workspace_role(allowed_roles)` dependency on **every** workspace-scoped route (removing substring `"owner" in user_role` bug).

---

## 6. Unified Frontend Architecture (`apps/studio`)

- **Stack:** React 19 + TypeScript (strict mode) + Vite 6 + Tailwind CSS v4 + `@tanstack/react-query` v5 + React Router v7 (`>=7.18.7`, resolving root `npm audit` `react-router` CVEs).
- **Code Splitting:** Lazy-load heavy studios (`DesignStudio`, `VideoClippingStudio`) via `React.lazy` + `Suspense` so initial JS chunk stays `<250 KB` (down from `805.5 KB`).
- **Design System (`packages/ui`):** Semantic CSS variables (`--bg`, `--surface`, `--surface-2`, `--text`, `--text-muted`, `--accent`, `--accent-contrast`, `--border`) supporting **both** Light and Dark modes cleanly with verified WCAG AA contrast (eliminating the black-on-black hero bug), responsive mobile drawer navigation, accessible `<Dialog role="dialog" aria-modal="true">` modals (no `window.alert`/`confirm`), and zero external Unsplash hotlinks.
- **Embeddable Mode (`/embed/editor?token=...`):** Stripped-down chrome mode rendering only `<SceneEditor />` + Quality Gate panel for iframe/SDK embedding inside an acquirer's host app via `window.postMessage` handshake.

---

## 7. Deployment & Portability Architecture

- **Single-Command Local / Self-Hosted Stack (`infrastructure/docker-compose.yml`):**
  - `api` (FastAPI + Playwright/Chromium libs)
  - `worker` (Python worker + **LGPL FFmpeg with `libopenh264`** + pre-cached `faster-whisper` `tiny.en`)
  - `studio` (Nginx serving built React SPA + reverse-proxying `/api`)
  - `postgres` (PostgreSQL 16) + `redis` (optional broker/rate-limit store in cloud profile; SQLite profile available for zero-dependency single-box demos).
- **White-Label Branding Injection:** Mounting `config/brand.json` customizes app title, logo SVG, accent colors, email sender, and JWT issuer without recompiling code.
