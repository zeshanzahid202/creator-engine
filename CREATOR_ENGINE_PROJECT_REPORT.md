# Creator Engine — Complete Read-Only Project Audit Report

**Audit Date:** 2026-12-21  
**Audit Type:** Strictly Read-Only (zero project files edited, deleted, renamed, formatted, or installed; only this report was created)  
**Repository Root:** `03-UniEraX-Creator-Engine`  
**Git Branch:** `dev/acquisition-mvp`  
**HEAD Commit:** `4e9c4bf217bde8775f6b34d4ee0a61736cfded05` (`fix(phase-01): stabilize video_composer, TS types, asset previews, tests, copilot wiring & UI status`)

---

## 1. Project Identity

Creator Engine is an **npm workspaces monorepo** (with two non-workspace sub-apps: `apps/brand-studio` and `apps/desktop`, plus a local Python SDK in `packages/python-sdk/`).

### Root Structure (3 levels, excluding `node_modules`, `.git`, `__pycache__`, `dist`, `dist_rc`, `.pytest_cache`)

```text
03-UniEraX-Creator-Engine/
├── .env.example
├── .gitignore
├── package.json
├── package-lock.json
├── pytest.ini
├── tsconfig.base.json
├── STEP_01_BASELINE.md … STEP_30_FINAL_AUDIT_AND_HANDOFF.md
├── apps/
│   ├── api/                 # FastAPI backend (Python 3.14)
│   │   ├── app/main.py
│   │   ├── migrations/
│   │   ├── requirements.txt
│   │   └── tests/test_api_v1.py
│   ├── brand-studio/        # Standalone Express 5 + React 19 + Drizzle/SQLite app (NOT in root workspaces)
│   │   ├── client/
│   │   ├── server/
│   │   ├── sdk/
│   │   └── app.db
│   ├── dashboard/           # Legacy React 18 + Vite dashboard (@unierax/dashboard)
│   │   └── src/
│   ├── desktop/             # Electron 40 Windows wrapper + FastAPI sidecar (NOT in root workspaces)
│   │   ├── assets/
│   │   └── src/{main.cjs, preload.cjs}
│   ├── studio/              # Primary 16-studio Creator OS frontend (@creator-engine/studio)
│   │   └── src/
│   ├── website/             # Marketing website (@unierax/website)
│   │   └── src/
│   └── worker/              # Background job polling worker (Python)
│       ├── handlers/
│       ├── jobs/
│       └── services/worker_service.py
├── engines/                 # Proprietary Python creative engines (13 domain modules)
│   ├── audio_analysis/
│   ├── campaign/
│   ├── captions/
│   ├── clipping/
│   ├── enhancement/
│   ├── intelligence/
│   ├── media/
│   ├── orchestration/
│   ├── quality/
│   ├── reflow/
│   ├── reframing/
│   ├── rendering/
│   ├── scene_analysis/
│   ├── security/
│   ├── shared_contracts/
│   └── transcription/
├── packages/
│   ├── brand-engine/        # TS BrandDNA helpers (@creator-engine/brand-engine)
│   ├── python-sdk/          # Installable local Python SDK & creator-engine CLI (pyproject.toml)
│   ├── scene-engine/        # TS SceneGraph helpers & snapping (@creator-engine/scene-engine)
│   ├── sdk/                 # TS REST client (@creator-engine/sdk)
│   ├── shared/              # Legacy JS shared helpers (@unierax/shared)
│   ├── shared-contracts/    # TS shared SceneGraph/BrandDNA contracts (@creator-engine/shared-contracts)
│   └── ui/                  # Legacy JSX shared UI components (@unierax/ui)
├── docs/                    # Tracker, architecture, design, developer platform, license gate, SBOM
├── scripts/                 # start-local.ps1, start-local.sh, validate-env.py, test-runner.js, build_release_rc.py
├── storage/                 # exports/, previews/, temporary/, typevault/, uploads/, unierax.db
├── tests/                   # 41 Python test files (incl. apps/api/tests/) + 1 JS/MJS contract test
├── audit_evidence/          # step-01/ … step-30/ screenshots and manifests
├── AUDIT_OUTPUT/            # Historical audit logs & screenshots
├── release/                 # RELEASE_MANIFEST.json, CHECKSUMS.sha256
├── research/repositories/   # openreel-video/
└── _quarantine/             # Quarantined Hatch-origin reference code (excluded from builds/packages)
```

### Apps & Packages Table

| Path | Package Name | Purpose | Dev Command | Port |
| :--- | :--- | :--- | :--- | :--- |
| `apps/website` | `@unierax/website` v1.0.0 | Marketing site, docs, pricing, download center, login/signup | `npm run dev:website` | `3000` |
| `apps/dashboard` | `@unierax/dashboard` v1.0.0 | Legacy video/ops dashboard (5/15 pages wired to API) | `npm run dev:dashboard` | `3001` |
| `apps/studio` | `@creator-engine/studio` v1.0.0 | Primary Creator OS (16 studios + Project Launcher) | `npm run dev:studio` | `3002` |
| `apps/api` | FastAPI app (`app.main:app`) | Primary REST API (224 route decorators across 23 files) | `npm run dev:api` | `8000` |
| `apps/worker` | Python worker | Background media/AI job polling worker | Started by `apps/api/app/main.py` lifespan or `apps/worker/main.py` | N/A |
| `apps/desktop` | `@creator-engine/desktop` v1.1.0-RC.3 | Electron 40 Windows wrapper managing FastAPI sidecar | `npm --prefix apps/desktop start` | Ephemeral loopback (`18080` preferred) |
| `apps/brand-studio` | `unierax-creator-brand-studio` v1.0.0 | Separate Express 5 + Drizzle + React 19 brand app (non-workspace) | `npm run dev:brand-studio` | `preview: 4173` (server uses `PORT` env) |
| `packages/sdk` | `@creator-engine/sdk` v1.0.0 | Typed TypeScript API client (`CreatorEngineClient`) | Library (`typecheck` script) | N/A |
| `packages/shared-contracts` | `@creator-engine/shared-contracts` v1.0.0 | TS SceneGraph v1.0 / BrandDNA v1.0 contracts | Library | N/A |
| `packages/scene-engine` | `@creator-engine/scene-engine` v1.0.0 | TS snapping & timeline utilities | Library | N/A |
| `packages/brand-engine` | `@creator-engine/brand-engine` v1.0.0 | TS BrandDNA engine helpers | Library | N/A |
| `packages/python-sdk` | `creator-engine-sdk` v1.0.0 | Installable Python SDK & `creator-engine` CLI | `python -m creator_engine_sdk.cli` | N/A |
| `packages/shared` | `@unierax/shared` v1.0.0 | Legacy JS helpers for website/dashboard | Library | N/A |
| `packages/ui` | `@unierax/ui` v1.0.0 | Legacy JSX Badge/Button/Card/ThemeToggle | Library | N/A |

---

## 2. Stack & Tooling

- **Package Manager & Lockfile:** `npm` v`11.16.0` with root `package-lock.json` (plus separate `apps/brand-studio/package-lock.json` and `apps/desktop/package-lock.json`).
- **Node / Python Versions (observed on host):** Node `v24.18.1`, Python `3.14.5`.
- **Root JS Dev Tooling (`package.json`):** `vite ^6.0.7`, `@vitejs/plugin-react ^4.3.4`, `typescript ^5.9.3`, `tailwindcss ^3.4.17`, `postcss ^8.4.49`, `autoprefixer ^10.4.20`, `concurrently ^10.0.7`, `@types/react ^18.3.32`, `@types/react-dom ^18.3.7`.
- **Primary Frontend (`apps/studio/package.json`):** `react ^18.3.1`, `react-dom ^18.3.1`, `konva ^10.14.0`, `wavesurfer.js ^8.1.2`, `@lottiefiles/dotlottie-react ^0.22.4`, `@iconify/react ^6.0.5`, `@iconify-json/lucide ^1.2.168`, `lucide-react ^1.93.0`, `cmdk ^1.1.1`, `marked ^18.4.2`, `react-resizable-panels ^4.27.4`.
- **Dashboard (`apps/dashboard/package.json`):** `react ^18.3.1`, `react-router-dom ^7.18.7`, `zustand ^5.0.2`, `recharts ^2.15.0`, `lucide-react ^0.469.0`.
- **Website (`apps/website/package.json`):** `react ^18.3.1`, `react-router-dom ^7.18.7`, `lucide-react ^0.469.0`.
- **Brand Studio (`apps/brand-studio/package.json`):** `react ^19.2.0`, `express ^5.1.0`, `drizzle-orm 0.45.2`, `zod ^4.3.6`, `@tanstack/react-query ^5.90.0`, `recharts ^2.15.3`, `jszip ^3.10.1`, `helmet ^8.1.0`, `cors ^2.8.5`, `tailwindcss ^4.1.13`, `typescript ^5.6.3`, `vite ^6.2.0`, `tsx ^4.19.3`, `@hatch/space-sdk file:./sdk`.
- **Desktop (`apps/desktop/package.json`):** `electron ^40.10.2`, `electron-builder ^26.18.0`.
- **Backend API (`apps/api/requirements.txt`):** `fastapi>=0.115.0`, `uvicorn[standard]>=0.32.0`, `pydantic>=2.10.0`, `sqlalchemy>=2.0.36`, `aiosqlite>=0.20.0`, `alembic>=1.14.0`, `pyjwt>=2.10.0`, `cryptography>=44.0.0`, `python-multipart>=0.0.17`, `httpx>=0.28.1`, `numpy>=2.0.0`, `opencv-python>=4.10.0`, `pytest>=8.0.0`. Optional commented-out: `scenedetect>=0.6.4`, `faster-whisper>=1.1.0`, `av>=14.0.0`.
- **Python SDK (`packages/python-sdk/pyproject.toml`):** `setuptools>=68.0`, `requires-python >=3.11`, `httpx>=0.27.0`.

---

## 3. Git State

- **Branch:** `dev/acquisition-mvp`
- **Latest Commit:** `4e9c4bf217bde8775f6b34d4ee0a61736cfded05` — `fix(phase-01): stabilize video_composer, TS types, asset previews, tests, copilot wiring & UI status`
- **Remotes:** None configured (`git remote -v` returned empty).
- **Uncommitted Changes:** **125 total** (**32 modified tracked**, **93 untracked**).
  - **Modified tracked (32):** `apps/api/app/api/v1/endpoints/{audio,batch,campaigns,genome,health,images,media_and_jobs,publishing,reviews,stock,workflows}.py`, `apps/api/app/api/v1/router.py`, `apps/api/app/core/storage_security.py`, `apps/brand-studio/package.json`, `apps/desktop/src/main.cjs`, `apps/studio/src/App.tsx`, `apps/studio/src/components/{AnalyticsAndPublishingPanel,AssistantDrawer,ClippingAndVideoGenPanel,DesignCanvasStudio,ImageAndAnimationPanel,ProductionPanels,ProviderControlPanel,UnifiedAssetLibraryPanel,WorkflowAndBatchPanel}.tsx`, `apps/website/src/pages/{DownloadCenter,Features}.jsx`, `engines/enhancement/image_studio.py`, `engines/reflow/template_catalog.py`, `engines/shared_contracts/__init__.py`, `packages/sdk/src/index.ts`, `packages/shared-contracts/src/index.ts`.
  - **Untracked (93):** `STEP_01_BASELINE.md`–`STEP_30_FINAL_AUDIT_AND_HANDOFF.md`, `apps/api/app/api/v1/endpoints/developer.py`, `audit_evidence/step-01/`–`audit_evidence/step-30/`, `docs/{COMPLETE_FEATURE_MATRIX.md,DEPENDENCY_REVIEW.md,DEVELOPER_PLATFORM.md,LICENSE_AND_REDISTRIBUTION_GATE.md,MASTER_EXECUTION_TRACKER.md,PRODUCT_FEATURE_MATRIX.csv,architecture/,design/,sbom/}`, `engines/media/starter_packs.py`, `packages/python-sdk/`, `tests/test_step03_*.py`–`tests/test_step28_*.py`.

---

## 4. Frontend Per App

### A. Primary Studio (`apps/studio`)
- **Shell & Routing:** State-driven `StudioTab` in `apps/studio/src/App.tsx` (1,167 lines): `"overview" | "design" | "images" | "video" | "video-gen" | "audio" | "writing" | "animation" | "brands" | "campaigns" | "assets" | "clipping" | "publishing" | "analytics" | "workflows" | "reviews" | "integrations"`.
- **State Management:** React `useState`/`useEffect`/`useMemo` + `localStorage` (`ce_studio_access_token`, `ce_atelier_theme`, `ce_reduced_motion`, `ce_last_studio_tab`).
- **API Client:** `CreatorEngineClient` from `@creator-engine/sdk` (`packages/sdk/src/index.ts`).
- **Auth Flow:** Login / Register form calling `/auth/login` & `/auth/register`, storing Bearer JWT in `localStorage` under `ce_studio_access_token`.
- **Mock Data Check:** **0** mock-data files found (`ProviderControlPanel.tsx:385` only contains the phrase `"zero hardcoded presets"` in UI subtitle).

### B. Legacy Dashboard (`apps/dashboard`)
- **Routes (`apps/dashboard/src/App.jsx`, 25 routes):** `/`, `/projects`, `/media-library`, `/brand-kits`, `/clipping`, `/editor`, `/captions`, `/smart-reframe`, `/enhancement`, `/color-grading`, `/ai-writing`, `/thumbnails`, `/planner`, `/trends`, `/analytics`, `/publishing`, `/automations`, `/agency`, `/clients`, `/team`, `/approvals`, `/billing`, `/notifications`, `/admin`, `/settings`.
- **State / API:** `zustand ^5.0.2`, `AuthContext.jsx`, `WorkspaceContext.jsx`, `services/apiClient.js` (`import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1"`).
- **Real API vs UI-Only Pages:**
  - **5 pages import `apiClient`:** `ClippingStudio.jsx`, `DashboardOverview.jsx`, `MediaLibrary.jsx`, `Projects.jsx`, `VideoEditor.jsx`.
  - **10 pages do NOT import `apiClient` (UI-only / local state):** `AIWritingStudio.jsx`, `AgencySuite.jsx`, `CaptionStudio.jsx`, `ColorGradingStudio.jsx`, `ContentPlanner.jsx`, `EnhancementLab.jsx`, `ManagementSuite.jsx`, `MultiPublishing.jsx`, `SmartReframeStudio.jsx`, `ThumbnailStudio.jsx`.

### C. Website (`apps/website`)
- **Routes (`apps/website/src/App.jsx`, 16 routes):** `/`, `/features`, `/showcase`, `/docs`, `/clipping`, `/editor`, `/download`, `/solutions/creators`, `/solutions/agencies`, `/pricing`, `/about`, `/contact`, `/login`, `/signup`, `/privacy`, `/terms`.
- **API Usage:** Only `apps/website/src/pages/Login.jsx` hits `http://127.0.0.1:8000/api/v1`; all other pages are static marketing/documentation React views.

### D. Brand Studio (`apps/brand-studio`)
- **Client (`apps/brand-studio/client/src/`, 11 files):** `App.tsx`, `DesignStudio.tsx`, `Panels.tsx`, `WritingStudio.tsx`, `api.ts`, `scene.ts`, `theme.css`, `ui.tsx`, `zip.ts`.
- **Server (`apps/brand-studio/server/src/`, 3 files):** `server.ts`, `actions.ts`, `schema.ts` backed by Drizzle ORM + SQLite (`apps/brand-studio/app.db`). Uses local `@hatch/space-sdk`.

---

## 5. Backend / API

- **Framework:** FastAPI (`apps/api/app/main.py`) with `CORSMiddleware`, `SecurityAndRateLimitMiddleware`, `RequestIDMiddleware`, and global exception handlers with secret redaction (`engines.security.guards.redact_secrets`).
- **Database:** SQLite via `sqlite+aiosqlite:///./storage/unierax.db` (`apps/api/app/config/settings.py:44-46`), WAL/foreign-key pragmas in `apps/api/app/core/database.py`, Alembic migrations in `apps/api/migrations/`.
- **Auth Method:** Bearer JWT (`HS256` via `PyJWT`), password hashing via `argon2` (`apps/api/app/core/auth.py`), revocation table `revoked_tokens`.
- **WebSockets:** **NOT FOUND** in `apps/api/app/api/v1/endpoints/*.py` (real-time collaboration in `reviews.py` uses authenticated polling via `GET /reviews/events?workspace_id=...&since_id=...`).
- **File Storage:** Local filesystem under `storage/{uploads,previews,exports,temporary,typevault}` with canonical path checking (`resolve_safe_storage_path`, `to_relative_storage_path` in `apps/api/app/core/storage_security.py`).
- **Background Jobs:** `apps/worker/services/worker_service.py` polling loop started inside `apps/api/app/main.py` lifespan (`concurrency: 1`), handlers in `apps/worker/handlers/{ai_clipping,base,export,media_probe,reframe,thumbnail,trim}_handler.py`.

### Endpoint Groups (`apps/api/app/api/v1/endpoints/`, **224 route decorators** across 23 files)

| File | Route Count | Key Prefix / Notes |
| :--- | ---: | :--- |
| `media_and_jobs.py` | 27 | `/media`, `/jobs`, `/clips`, `/exports`, `/usage`, `/notifications` |
| `scenes.py` | 20 | `/scenes` (templates, import-svg, trace-image, reflow, export, animations) |
| `providers.py` | 18 | `/providers`, `/assets/external` |
| `audio.py` | 13 | `/audio` (extract/process/mix WAV, local TTS, catalog, presets) |
| `clipping.py` | 13 | Clipping analyze, transcript, candidates, batch-export, ollama status |
| `library.py` | 13 | `/library` (favorites, recent, collections, brand-assets, licenses, search) |
| `fonts.py` | 12 | `/fonts` (TypeVault catalog, download, remove, pairings, layouts) |
| `projects.py` | 11 | `/projects` (CRUD, duplicate, archive, restore, export/import) |
| `writing.py` | 11 | `/writing` (generate, stream, brief, brand-voice, assistant, export-docx) |
| `stock.py` | 10 | `/stock` (catalog, preview, import, starter packs CRUD/verify/export) |
| `publishing.py` | 8 | `/publishing` (providers, posts CRUD, publish, `.ics`, checklist) |
| `developer.py` | 7 | `/developer` (webhooks, extensions validate/examples, openapi-coverage) |
| `workflows.py` | 7 | `/workflows` (dag-definition, recipes, validate-dag, execute, retry, cancel) |
| `workspaces.py` | 7 | `/workspaces` (CRUD, members, settings) |
| `batch.py` | 6 | `/batch` (list, get, execute, item retry, preview-csv, cancel) |
| `images.py` | 6 | `/images` (assets, upload, metadata, process, download, insert-to-scene) |
| `reviews.py` | 6 | `/reviews` (list, create, comments, decide, events, manifest) |
| `auth.py` | 5 | `/auth` (register, login, logout, me, onboarding) |
| `brands.py` | 5 | `/brands` (CRUD, versions, validate-content) |
| `elements.py` | 4 | `/elements` (list, get, preview, import) |
| `genome.py` | 4 | `/intelligence` (genome, synthesize, cross-studio, transfer) |
| `health.py` | 4 | `/health`, `/health/media-license`, `/ready`, `/modules/manifest` |
| `video_gen.py` | 4 | `/video-gen` (providers/status, jobs CRUD/cancel) |
| `campaigns.py` | 3 | `/campaigns` (list, create, export-zip) |

### Database Models (`apps/api/app/models/`, **38 tables** across 6 files)

- **`identity.py` (6):** `profiles`, `workspaces`, `workspace_members`, `workspace_invitations`, `user_preferences`, `revoked_tokens`
- **`projects.py` (4):** `projects`, `project_settings`, `media_folders`, `media_assets`
- **`editing.py` (6):** `timelines`, `timeline_revisions`, `caption_tracks`, `caption_segments`, `render_jobs`, `exports`
- **`ai.py` (7):** `processing_jobs`, `job_attempts`, `transcripts`, `transcript_segments`, `detected_scenes`, `clip_candidates`, `clips`
- **`business.py` (4):** `usage_events`, `brand_kits`, `notifications`, `audit_logs`
- **`creative.py` (13):** `brand_dna_versions`, `scene_documents`, `scene_revisions`, `copy_documents`, `campaigns`, `campaign_deliverables`, `review_requests`, `review_comments`, `workflow_runs`, `batch_jobs`, `batch_items`, `creative_genome_profiles`, `workflow_definitions`
- **`publishing.py` (2):** `social_accounts`, `publishing_posts`

---

## 6. The 16 Modules + Project Launcher (`apps/studio`)

| # | Module | Status | What It Actually Does Today | Key Files | What Is Missing |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | Project Launcher | **WORKING** | Workspace/project CRUD, archive/restore, studio deep links, theme toggle, runtime/license badges | `apps/studio/src/components/ProjectLauncherHome.tsx`, `apps/api/app/api/v1/endpoints/projects.py` | Signed auto-updater |
| 1 | Design Studio | **WORKING** | Konva canvas, layers, clipboard (`Ctrl+C/V/D`), typed roles, Boolean ops, cubic SVG path editor, reusable symbols, SVG/PNG/PDF export | `apps/studio/src/components/DesignCanvasStudio.tsx`, `engines/reflow/{scene_graph,vector_ops,reflow_solver}.py`, `apps/api/app/api/v1/endpoints/scenes.py` | Collaborative multi-cursor editing |
| 2 | Image Studio | **WORKING** | Upload, metadata, brightness/contrast/saturation/temperature, metadata strip, undo/redo recipes, before/after split, histogram | `apps/studio/src/components/ImageAndAnimationPanel.tsx`, `engines/enhancement/image_studio.py`, `apps/api/app/api/v1/endpoints/images.py` | In-painting / AI upscaling |
| 3 | Video Studio | **WORKING** | Multi-clip timeline, undo/redo, zoom, lock V1, playhead, A1 mute/gain, SRT captions, transitions, LUT presets, FFmpeg MP4 compose | `apps/studio/src/components/ProductionPanels.tsx`, `engines/rendering/video_composer.py`, `apps/api/app/api/v1/endpoints/media_and_jobs.py` | LGPL FFmpeg replacement for commercial bundling |
| 4 | AI Video Studio | **PARTIAL** | Persistent job queue, cancel, mode/aspect/duration, paid consent gate, honest fail-closed `503` without keys/ComfyUI | `apps/studio/src/components/ClippingAndVideoGenPanel.tsx`, `engines/intelligence/video_gen_registry.py`, `apps/api/app/api/v1/endpoints/video_gen.py` | Live provider keys / running ComfyUI instance |
| 5 | Audio Studio | **WORKING** | WaveSurfer waveform, 6 DSP presets, 2-track WAV mix, undo/redo, local SAPI5 TTS voiceover, catalog preview/import | `apps/studio/src/components/ProductionPanels.tsx`, `engines/media/audio_library.py`, `engines/intelligence/local_tts.py`, `apps/api/app/api/v1/endpoints/audio.py` | Live Whisper GPU/large model setup |
| 6 | Writing Studio | **WORKING** | Markdown editor, word count, LTR/RTL toggle, Find & Replace, revisions compare/restore, brief/voice gen, DOCX/PPTX/PDF export, Copilot | `apps/studio/src/components/ProductionPanels.tsx`, `engines/rendering/office_exporter.py`, `apps/api/app/api/v1/endpoints/writing.py` | Configured cloud LLM keys for live AI |
| 7 | Animation Studio | **WORKING** | Motion projects, FPS (`15/24/30`), loop, custom keyframe editor (`opacity`, `x/y`, `rotation`, `scaleX`), easing, WebM export | `apps/studio/src/components/ImageAndAnimationPanel.tsx`, `engines/rendering/animation_exporter.py`, `apps/api/app/api/v1/endpoints/scenes.py` | Lottie authoring editor |
| 8 | BrandDNA Studio | **WORKING** | Versioned BrandDNA v1.0, JSON import/export, QualityGate checks, Creative Genome synthesis & cross-studio transfer | `apps/studio/src/components/ProductionPanels.tsx`, `engines/quality/{brand_dna,quality_gate}.py`, `apps/api/app/api/v1/endpoints/{brands,genome}.py` | External brand guideline PDF scraping |
| 9 | Campaign Factory | **WORKING** | Brief/audience/CTA/template form, multi-format deliverables, deliverable inspector, missing BrandDNA warning, ZIP with provenance & licenses, 7-step pipeline trigger/retry | `apps/studio/src/components/ProductionPanels.tsx`, `engines/campaign/factory.py`, `apps/api/app/api/v1/endpoints/campaigns.py` | Cloud AI copy without configured keys |
| 10 | Asset Library | **WORKING** | Unified local/stock/elements/templates/fonts/external search, favorites, collections, SHA-256 optional starter packs (MP4/WAV) | `apps/studio/src/components/UnifiedAssetLibraryPanel.tsx`, `engines/media/{stock_library,starter_packs,creative_elements,typevault}.py`, `apps/api/app/api/v1/endpoints/{stock,elements,library,fonts}.py` | Downloaded font binaries (`storage/typevault/fonts` has 0 files) |
| 11 | Clipping Studio | **WORKING** | Candidate queue (approve/reject/remove), smart reframe, timed transcript editor, caption burn-in presets, batch export | `apps/studio/src/components/ClippingAndVideoGenPanel.tsx`, `engines/clipping/`, `apps/api/app/api/v1/endpoints/clipping.py` | Real `faster-whisper` enabled by default (currently commented in `requirements.txt`) |
| 12 | Publishing Studio | **PARTIAL** | `QUEUE/DAY/WEEK/MONTH` views, timezone, hashtags, approval state, `.ics` export, manual checklist, fail-closed `503` live publish | `apps/studio/src/components/AnalyticsAndPublishingPanel.tsx`, `apps/api/app/api/v1/endpoints/publishing.py` | Live OAuth credentials & test accounts (YouTube, Meta, LinkedIn, TikTok) |
| 13 | Analytics Studio | **PARTIAL** | Real SQLite operational metrics, date window, timezone, CSV/JSON export, strict separation from external insights | `apps/studio/src/components/AnalyticsAndPublishingPanel.tsx`, `apps/api/app/api/v1/endpoints/media_and_jobs.py` | Live OAuth external social insights |
| 14 | Automation Studio | **WORKING** | Interactive `WorkflowCanvas` (drag/nudge/zoom, typed port & cycle rejection, save/reopen, recipes, Copilot confirm), CSV preview/escaping/dedup, 10-row batch ZIP, cancel/retry | `apps/studio/src/components/WorkflowAndBatchPanel.tsx`, `engines/campaign/{workflow_engine,batch_engine}.py`, `apps/api/app/api/v1/endpoints/{workflows,batch}.py` | Persistent server-side canvas coordinates (currently `localStorage`) |
| 15 | Review & Collaboration | **PARTIAL** | Hashed tokens, coordinate/timecode comment anchors, stale-approval `409` guard, RBAC, manifest export, authenticated event polling, member list | `apps/studio/src/components/ProductionPanels.tsx`, `apps/api/app/api/v1/endpoints/{reviews,workspaces}.py` | WebSockets & full multi-user CRDT canvas editing |
| 16 | Providers & Vault | **WORKING** | Encrypted Fernet vault, live model discovery, free-tier filtering, Offline Mode, Pexels disabled by policy, Developer Platform (webhooks/extensions/CLI/Python SDK) | `apps/studio/src/components/ProviderControlPanel.tsx`, `engines/intelligence/{external_providers,vault}.py`, `apps/api/app/api/v1/endpoints/{providers,developer}.py` | OS keychain integration (uses file-backed Fernet key) |

**Studio Counts (16 modules + Project Launcher = 17 items):**
- **WORKING:** 13
- **PARTIAL:** 4 (AI Video, Publishing, Analytics, Review & Collaboration)
- **BROKEN:** 0
- **PLANNED-ONLY:** 0 *(Note: legacy `apps/dashboard` has 10/15 UI-only pages without `apiClient`.)*

---

## 7. Design System (Current Code)

- **Studio (`apps/studio/src/styles.css` — Atelier theme):**
  - **Dark (`:root`):** `--ce-bg: #111110`, `--ce-surface: #191816`, `--ce-elevated: #23221E`, `--ce-chrome: #161513`, `--ce-border: #312F2A`, `--ce-border-strong: #4A463E`, `--ce-text: #F4F1EB`, `--ce-muted: #A6A095`, `--ce-accent: #2563EB`, `--ce-accent-hover: #3B82F6`, `--ce-teal: #38BDF8`, `--ce-danger: #EF4444`, `--ce-warn: #F59E0B`, `--ce-ok: #10B981`.
  - **Light (`[data-theme="light"]`):** `--ce-bg: #FAF8F4`, `--ce-surface: #FFFFFF`, `--ce-elevated: #EFECE4`, `--ce-chrome: #F5F2EB`, `--ce-border: #DFD9CD`, `--ce-border-strong: #C6BEB0`, `--ce-text: #151412`, `--ce-muted: #6A655E`, `--ce-accent: #1D4ED8`, `--ce-accent-hover: #1E40AF`, `--ce-teal: #0284C7`.
  - **Fonts:** `"Inter"` (UI sans), `"JetBrains Mono"` / `"Cascadia Code"` / `Consolas` (mono), Georgia serif in Website.
  - **Media Queries:** `prefers-reduced-motion: reduce`, `max-width: 1024px`, `max-width: 820px`.
- **Website (`apps/website/tailwind.config.js`):** Matches Studio Atelier Obsidian/Pearl palette (`#111110` / `#FAF8F4`, `#2563EB` / `#1D4ED8`, Georgia serif headings).
- **Dashboard (`apps/dashboard/tailwind.config.js`):** Divergent legacy palette (`#101116` / `#F6F6FA`, violet accent `#A18AFF` / `#7650D7`, `Space Grotesk` headings).

---

## 8. Assets & Resources (Real Counts from Code & Disk)

| Resource | Count | Source / Evidence |
| :--- | ---: | :--- |
| SceneGraph Templates | **42** | `engines.reflow.reflow_solver.get_scene_templates()` |
| Built-in Clean-Room Stock Items | **19** | `engines/media/stock_library.py` (`STOCK_CATALOG`) |
| Optional Starter Packs | **2** (**4** items: 2 MP4 + 2 WAV) | `engines/media/starter_packs.py` (`STARTER_PACKS`) |
| Creative Vector Elements | **48** (9 categories) | `engines/media/creative_elements.py` (`CREATIVE_ELEMENTS_CATALOG`) |
| Audio Resource Catalog | **13** (4 categories, 6 presets) | `engines/media/audio_library.py` (`AUDIO_RESOURCE_CATALOG`) |
| Google Fonts Catalog Entries | **65** | `engines/media/data/google_fonts_catalog.json` |
| Downloaded TypeVault Font Files | **0** | `storage/typevault/fonts/` |
| Iconify Lucide Icons | **2,293** | `node_modules/@iconify-json/lucide/icons.json` |
| Storage Files (`storage/`) | `exports: 10`, `previews: 10`, `temporary: 76`, `typevault: 2`, `uploads: 6`, `unierax.db: 638,976 bytes` | `storage/` |

---

## 9. Providers & Integrations (Names Only)

- **External Discovery / LLM / TTS (`engines/intelligence/external_providers.py`):**
  - **Local / Free-No-Key:** `ollama` (optional local LLM), `openverse`, `iconify`, `dotlottie`, `google_fonts`.
  - **Require API Key (Vault):** `gemini`, `groq`, `openrouter`, `huggingface`, `elevenlabs`, `unsplash`, `pixabay`.
  - **Explicitly Disabled by Policy:** `pexels`.
- **AI Video Generation (`engines/intelligence/video_gen_registry.py`):**
  - `comfyui_local` (optional local server), `gemini_veo`, `runway_api`, `luma_dream_machine` (all unconfigured -> fail-closed `503`).
- **Social Publishing OAuth (`apps/api/app/api/v1/endpoints/publishing.py`):**
  - `youtube`, `instagram`, `facebook`, `linkedin`, `tiktok` (all `unconfigured` without app credentials).

---

## 10. Quality & Read-Only Checks

- **Test Files:** **41** Python test files (`tests/test_*.py` + `apps/api/tests/test_api_v1.py`), **1** JS/MJS test (`tests/test_ts_contracts.mjs`).
- **Read-Only Checks Executed During This Audit:**
  - `npm run typecheck:studio` (`tsc --noEmit` across `apps/studio`, `packages/shared-contracts`, `packages/scene-engine`, `packages/brand-engine`, `packages/sdk`): **EXIT 0 (0 errors)**.
  - `npm --prefix apps/brand-studio run typecheck` (`tsc --noEmit` client + server): **EXIT 0 (0 errors)**.
  - `node tests/test_ts_contracts.mjs`: **PASS** (`TS Contract Verification Passed: SceneGraph v1.0, BrandDNA v1.0 & OpenReel Snapping/Timeline`).
- **Checks Skipped (To Preserve Strict Read-Only State):** `pytest` and `vite build` were **not** re-run during this audit because they write cache/dist files. Most recent recorded run prior to this audit (`STEP_30_FINAL_AUDIT_AND_HANDOFF.md`): `107 passed, 1 skipped in 285.74s`; Studio/Dashboard/Website builds passed.

---

## 11. TODO / FIXME / HACK / XXX Comments

- **Total found (excluding `node_modules`, `.git`, `dist`, `dist_rc`, `_backups`, `_quarantine`, `research`, `audit_evidence`, `AUDIT_OUTPUT`):** **0** comments matching `\b(TODO|FIXME|HACK|XXX)\b`.

---

## 12. Security Risks Observed in Code

- **Hardcoded secret patterns (`sk-`, `AIza`, `ghp_`, `AKIA`):** **0 files** matched outside tests.
- **Frontend `VITE_*SECRET/KEY/TOKEN/PASSWORD` exposures:** **0 files** matched.
- **`shell=True` subprocess calls:** **0** (`engines/rendering/utils/ffmpeg_base.py` only mentions `shell=True` in comments explaining it is forbidden).
- **`dangerouslySetInnerHTML`:** **1 occurrence** — `apps/studio/src/components/ProductionPanels.tsx:596` (`renderSafeMarkdownHtml(editorMarkdown)`); relies on sanitizer accuracy.
- **JWT Storage:** `apps/studio/src/App.tsx:124` stores Bearer JWT in `localStorage` (`ce_studio_access_token`), exposing it to any XSS vector if introduced.
- **Unauthenticated Endpoints (intentional public/local routes worth reviewing before public SaaS hosting):**
  - `batch.py`: `POST /preview-csv`
  - `workflows.py`: `GET /recipes`, `POST /validate-dag`
  - `developer.py`: `POST /extensions/validate`, `GET /extensions/examples`, `GET /openapi-coverage`
  - `fonts.py`: `GET /installed`, `GET /preferences`, `GET /export-manifest`
  - `stock.py`: `GET /packs`, `GET /packs/{pack_id}/verify`, `GET /packs/{pack_id}/export`, `GET /packs/{pack_id}/items/{item_id}/preview`
- **Other Observed Security/License Risks:**
  - `apps/api/app/config/settings.py`: `.env.example` lists `AUTH_ALLOW_LOCAL_DEV_BYPASS` (must remain disabled in production).
  - Local `ffmpeg` binary is **GPLv3** (`--enable-gpl --enable-version3` per `docs/LICENSE_AND_REDISTRIBUTION_GATE.md`).
  - Electron Windows NSIS installer (`dist_rc/desktop-win/Creator Engine-v1.1.0-RC.3-win-x64.exe`) is **unsigned**.
  - Fernet vault key uses local disk storage rather than OS keychain.
  - `apps/brand-studio/server/src/server.ts:114` and `apps/brand-studio/sdk/index.ts:71` use `sqlite.exec(...)` (SQLite API, not JS `eval`), safe only while given static migration SQL.

---

## 13. How to Run Everything

### Required Environment Variable Names (no values)
- **Root `.env.example`:** `APP_ENV`, `DEBUG`, `SECRET_KEY` (≥32 chars required at API startup), `AUTH_ISSUER`, `AUTH_AUDIENCE`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `API_HOST`, `API_PORT`, `ALLOWED_ORIGINS`, `DATABASE_URL`, `MEDIA_STORAGE_ROOT`, `STORAGE_UPLOADS`, `STORAGE_PREVIEWS`, `STORAGE_EXPORTS`, `STORAGE_TEMPORARY`, `FFMPEG_PATH`, `FFPROBE_PATH`, `MEDIA_VIDEO_CODEC`, `MEDIA_AUDIO_CODEC`, `MEDIA_ALLOW_GPL_CODECS`, `MEDIA_REQUIRE_LGPL`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `AI_PROVIDER_API_KEY`, `AI_PROVIDER_BASE_URL`, `AI_PROVIDER_MODEL`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, `SUPABASE_JWT_SECRET`.
- **`apps/api/.env.example` extras:** `PROJECT_NAME`, `VERSION`, `SUPABASE_SERVICE_ROLE_KEY`, `RATE_LIMIT_PER_MINUTE`, `AUTH_ALLOW_LOCAL_DEV_BYPASS`.
- **`apps/brand-studio/.env.example`:** `PORT`, `DATABASE_PATH`, `BLOBS_DIR`.

### Commands (in order)
1. `npm run install:all` and `pip install -r apps/api/requirements.txt`
2. Set `SECRET_KEY` (≥32 chars) and optional `DATABASE_URL`.
3. `npm run dev:api` → `http://127.0.0.1:8000`
4. `npm run dev:studio` → `http://127.0.0.1:3002` (or `npm run dev:studio:full` for both)
5. Optional: `npm run dev:website` (`:3000`), `npm run dev:dashboard` (`:3001`), `npm run dev:brand-studio` (Express + Vite), `npm --prefix apps/desktop start`.
- **Known Startup Problems:**
  - API exits immediately if `SECRET_KEY` is missing, `< 32` chars, or a placeholder (`apps/api/app/config/settings.py`).
  - Cold API import on OneDrive/Windows Defender took `26.465s` (warm `7.70s`), so Electron sidecar health timeout was raised to `60s` (`apps/desktop/src/main.cjs:59`).
  - `apps/desktop` and `apps/brand-studio` are NOT root npm workspaces; use `npm --prefix apps/desktop ...` / `npm --prefix apps/brand-studio ...`.
  - Protected DB files `apps/brand-studio/app.db` and `storage/unierax.db` may be locked by running external processes.

---

## 14. Honest Summary & Top 10 Gaps to a Sellable Product

- **Genuinely Finished (Local/Offline):** 13 of 17 Studio modules (Launcher + Design/Vector, Image, Video, Audio, Writing, Animation, BrandDNA, Campaign Factory, Asset Library/Starter Packs, Clipping, Automation DAG/Batch, Providers & Vault/Dev Platform) have real backend APIs, persistent SQLite tables, TypeScript SDK wiring, and zero TS errors.
- **Half-Done / Partial (4):** AI Video Studio (fail-closed `503`), Publishing Studio (offline calendar only), Analytics Studio (local DB only), Review & Collaboration (no WebSockets/CRDT). Also 10/15 pages in legacy `apps/dashboard` have no API calls, and `apps/brand-studio` is a separate un-merged stack.
- **Broken:** 0 core studios currently broken (last full pytest run: `107 passed, 1 skipped`).
- **Planned-Only / External:** Live cloud AI generation, live social OAuth publishing/insights, multi-cursor CRDT canvas editing, OS keychain vault, code-signed installer, bundled Python/LGPL FFmpeg runtime.

### Top 10 Gaps Ranked by Importance
1. **GPLv3 FFmpeg Licensing Blocker** (`docs/LICENSE_AND_REDISTRIBUTION_GATE.md`) — cannot bundle local GPLv3 FFmpeg in a proprietary commercial installer without compliance or replacing with LGPL FFmpeg.
2. **Unsigned Windows Installer & Unbundled Runtime** (`apps/desktop/package.json`) — triggers SmartScreen and still requires host Python 3.11+ & FFmpeg.
3. **Uncommitted Working Tree (125 changes) & Zero Git Remotes** — no off-machine backup/CI/CD pipeline yet.
4. **External OAuth & AI Provider Credentials Missing** — Publishing, Analytics external insights, and AI Video Studio are blocked without live keys/approved apps.
5. **Legacy `apps/dashboard` & `apps/brand-studio` Split** — divergent Tailwind palette in `dashboard`, 10/15 static pages, and duplicate React 19/Express app in `brand-studio` referencing `@hatch/space-sdk`.
6. **No WebSockets or Multi-User CRDT Sync** — collaboration uses polling (`GET /reviews/events`) rather than true real-time canvas sync.
7. **Authentication Hardening for SaaS** — JWT stored in `localStorage` instead of `HttpOnly` cookies; several catalog/preview/validation endpoints lack `get_current_user`.
8. **Optional AI Transcription Disabled by Default** — `faster-whisper`, `scenedetect`, and `av` are commented out in `apps/api/requirements.txt`.
9. **Legal/IP Counsel Review Pending** — SBOM inventory exists (81 Python packages), not formal legal clearance or IP assignment.
10. **Zero Downloaded Offline Font Binaries & Large Icon Chunk** — `storage/typevault/fonts/` has 0 font files on disk, and `iconify-lucide-data` is `107.87 KB gzip` in Studio `dist/`.
