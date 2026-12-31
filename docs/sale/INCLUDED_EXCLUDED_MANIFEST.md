# Creator Engine — Included / Excluded Manifest (`INCLUDED_EXCLUDED_MANIFEST.md`)

**Status:** Phase 4 — Verified against repo at base SHA `02600635f8e6eaddb7f855556a8cb54631381e74`  
**Companion Doc:** [`PRODUCT_PERIMETER.md`](PRODUCT_PERIMETER.md)

Classification Legend:
- `INCLUDE` — Part of the Creator Engine exclusive buyout scope.
- `ARCHIVE-SOURCE-ONLY` — Source preserved in git; not buyer-facing, not in default dev/build/demo flow.
- `EXCLUDE-FROM-DEAL` — Explicitly outside the deal; source preserved pending legal/rights verification or quarantine.
- `SHARED-DEPENDENCY` — Consumed by both an `INCLUDE` surface and an `ARCHIVE-SOURCE-ONLY` surface.
- `UNKNOWN-FOUNDER-DECISION` — Ambiguous ownership, product positioning, or transfer decision required from the founder.

---

## 1. Applications (`apps/*`)

| Path | Purpose (1 line) | Classification | Buyer-Facing | Default Flow | Key Dependencies / Dependents | Risk Flag |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `apps/studio/` | Canonical Unified Studio (Project Launcher + 16 modules, `:3002`) | `INCLUDE` | Yes | Yes | Uses FastAPI `:8000`; zero imports from `dashboard`, `brand-studio`, `@unierax/ui`, or `@hatch/*` | Check icon/font/media licences in Phase 6 |
| `apps/website/` | Marketing & Private Demo site (`:3000`, Darkroom Editorial) | `INCLUDE` | Yes | Yes | Imports `@unierax/ui` (`Navbar.jsx:4`, `About.jsx:2`, `AgencySolutions.jsx:3`, `Clipping.jsx:3`, `Contact.jsx:2`, `CreatorSolutions.jsx:3`, `Editor.jsx:3`, `Privacy.jsx:2`) | Remove `@unierax/*` scope name in Phase 6 |
| `apps/api/` | FastAPI multi-tenant REST API (`:8000`, 24 endpoint files, 225 live ops) | `INCLUDE` | Yes | Yes | Uses `engines/*`, SQLite/SQLAlchemy, Alembic `0001`–`0005` | Security hardening in Phase 5; host FFmpeg GPL check in Phase 6 |
| `apps/worker/` | Subprocess background job worker (`concurrency=1` default) | `INCLUDE` | No | Yes (embedded) | Shares `DATABASE_URL`, `MEDIA_STORAGE_ROOT`, FFmpeg CLI | FFmpeg LGPL policy in Phase 6 |
| `apps/desktop/` | Electron 40.10 Windows desktop shell wrapping Studio + FastAPI sidecar | `INCLUDE` | Yes (unsigned RC) | No (opt-in pack) | `extraResources` packs only `../studio/dist`, `../api`, `../worker`, `../../engines`, `../../database` (`apps/desktop/package.json:31-79`) | Unsigned RC; `appId`/`copyright` still reference `UniEraX` (`apps/desktop/package.json:5,19,21`) |
| `apps/dashboard/` | Legacy Phase 01 Creator Workbench (`:3001`) | `ARCHIVE-SOURCE-ONLY` | No | No | Imports `@unierax/ui` and `@unierax/shared`; nothing in `apps/studio` or `apps/website` imports it | Do not delete; keep out of demos |
| `apps/brand-studio/` | Hatch-origin Brand Studio prototype (Express 5 + Drizzle + React 19 + `@hatch/space-sdk`) | `EXCLUDE-FROM-DEAL` | No | No | Zero imports from rest of monorepo; self-contained `file:./sdk` (`@hatch/space-sdk`) | High rights/licence risk until Hatch SDK & provenance verified |

---

## 2. Packages (`packages/*`)

| Path | Purpose (1 line) | Classification | Buyer-Facing | Default Flow | Key Dependencies / Dependents | Risk Flag |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `packages/shared-contracts/` | Pure TS aspect presets, safe zones, white-label contracts | `INCLUDE` | No | Yes | Used by `apps/studio` typecheck | Clean-room TS |
| `packages/scene-engine/` | SceneGraph v1.0 contracts, validator, gradients, masks | `INCLUDE` | No | Yes | Used by `apps/studio` typecheck | Clean-room TS |
| `packages/brand-engine/` | BrandDNA v1.0 rules & WCAG 2.1 contrast helpers | `INCLUDE` | No | Yes | Used by `apps/studio` typecheck | Clean-room TS |
| `packages/sdk/` | Headless TypeScript client (`CreatorEngineClient`) | `INCLUDE` | Yes (SDK) | Yes | Used by `apps/studio` typecheck | Verify API contract alignment |
| `packages/python-sdk/` | Python client SDK (`creator_engine_sdk`) | `INCLUDE` | Yes (SDK) | No (standalone) | Targets FastAPI `:8000` | Clean-room Python |
| `packages/ui/` | Shared React UI primitives (`ThemeToggle`, `Badge`, `Button`, `Card`) | `SHARED-DEPENDENCY` | Indirect | Yes | Imported by BOTH `apps/website` (`INCLUDE`) and `apps/dashboard` (`ARCHIVE-SOURCE-ONLY`) | `@unierax/ui` npm scope rename in Phase 6 |
| `packages/shared/` | Shared constants (`NAVIGATION_SECTIONS`, `DEFAULT_PREVIEW_FRAME`, `DEFAULT_STUDIO_THUMBS`) | `ARCHIVE-SOURCE-ONLY` | No | No | Imported only by `apps/dashboard` (no imports in `apps/studio` or `apps/website`) | `@unierax/shared` npm scope; safe to archive with dashboard |

---

## 3. Core Engines, Database & Infrastructure

| Path | Purpose (1 line) | Classification | Buyer-Facing | Default Flow | Key Dependencies / Dependents | Risk Flag |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `engines/*` (16 modules) | Python engines: `audio_analysis`, `campaign`, `captions`, `clipping`, `enhancement`, `intelligence`, `media`, `orchestration`, `quality`, `reflow`, `reframing`, `rendering`, `scene_analysis`, `security`, `shared_contracts`, `transcription` | `INCLUDE` | No | Yes | Consumed by `apps/api` and `apps/worker`; bundled by `apps/desktop` | Audit OSS/FFmpeg/Whisper model licences in Phase 6 |
| `database/` | Alembic migrations (`0001`–`0005`, 43 runtime tables incl. `alembic_version`) | `INCLUDE` | No | Yes | Consumed by `apps/api`, `apps/worker`, `scripts/start-local.*` | SQLite default; PostgreSQL migration untested in Phase 4 |
| `docker/Dockerfile.lgpl-ffmpeg` | Draft LGPL FFmpeg container config | `INCLUDE` | No | No | Optional Linux deployment draft | Not verified in Phase 4 (Phase 6) |
| `infrastructure/` | Infrastructure configuration placeholders | `INCLUDE` | No | No | Monorepo layout | Not verified in Phase 4 |

---

## 4. Scripts (`scripts/*`)

| Path | Purpose (1 line) | Classification | Buyer-Facing | Default Flow | Key Dependencies / Dependents | Risk Flag |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `scripts/start-local.ps1` | Windows localhost launcher (Studio + API) | `INCLUDE` | No | Yes | Runs Alembic + `apps/studio` + `apps/api` | Updated in Phase 4 to drop `:3001` |
| `scripts/start-local.sh` | Linux/macOS localhost launcher (Studio + API) | `INCLUDE` | No | Yes | Runs Alembic + `apps/studio` + `apps/api` | Updated in Phase 4 to drop `:3001` |
| `scripts/test-runner.js` | Node monorepo verification runner | `INCLUDE` | No | Yes | Updated in Phase 4 to check `apps/studio` + `apps/website` (not archived `apps/dashboard`) | Check API health requires live server |
| `scripts/build_release_rc.py` | Clean-room RC packager (excludes `apps/brand-studio/`) | `INCLUDE` | No | No | Release engineering | Phase 6 packaging review |
| `scripts/assemble_acquisition_package.py` | Acquisition data-room assembler (excludes `brand-studio`, `.db`, `.env`, UniEraX products) | `INCLUDE` | No | No | Sale packaging | Phase 6 review |
| `scripts/audit_third_party_notices.py` | Third-party licence notice auditor | `INCLUDE` | No | No | Compliance tooling | Phase 6 |
| `scripts/create_acquisition_demo.py` | Isolated buyer demo data generator | `INCLUDE` | No | No | Demo prep | Not re-run in Phase 4 |
| `scripts/validate-env.py` | Environment variable validator | `INCLUDE` | No | No | Ops tooling | Phase 5 review |
| `scripts/migrate_phase3_db.py`, `scripts/migrate_phase4_db.py` | Historical phase DB migration helpers | `ARCHIVE-SOURCE-ONLY` | No | No | Legacy migration scripts | Superseded by Alembic `0001`–`0005` |

---

## 5. Excluded, Quarantined & Unknown Items

| Path | Purpose (1 line) | Classification | Buyer-Facing | Default Flow | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `_backups/` | Local historical backups | `EXCLUDE-FROM-DEAL` | No | No | Must never ship in buyer package |
| `_quarantine/` | Quarantined files/modules | `EXCLUDE-FROM-DEAL` | No | No | Must never ship in buyer package |
| `research/repositories/` | Third-party reference clones | `EXCLUDE-FROM-DEAL` | No | No | Not Creator Engine IP |
| `storage/*.db*`, `storage/uploads/*`, `.env*` | Local runtime state & credentials | `EXCLUDE-FROM-DEAL` | No | No | Gitignored; never tracked or shipped |
| `dist_rc/` | Local unsigned RC build outputs | `EXCLUDE-FROM-DEAL` | No | No | Rebuild cleanly in Phase 6 |
| `apps/website/src/pages/Login.jsx` | Local SQLite auth form on marketing site | `UNKNOWN-FOUNDER-DECISION` | Yes (`/login`, `/signup`) | Yes | Wired to `127.0.0.1:8000/api/v1/auth/*`; confirm whether to keep as local-dev helper or hide on public demo site |
| `@unierax/*` npm scopes & `com.unierax.creatorengine.desktop` | Legacy parent-company identifiers | `UNKNOWN-FOUNDER-DECISION` | Indirect | Yes | Must be renamed/transferred in Phase 6; UniEraX brand is excluded |
