# Creator Engine — Independent Source Code Audit (`docs/SOURCE_CODE_AUDIT.md`)

**Audit Date:** 2026-12-16  
**Audited Baseline:** `dev/acquisition-mvp` (Day 11 baseline commit `a1f242a` + Day 12 `apps/api/requirements.txt` manifest remediation)  
**Measurement Method:** Direct filesystem AST/line scan excluding `node_modules`, `dist`, `__pycache__`, `.venv`, `.git`, `_backups`, `storage`, and `.pytest_cache`.

---

## 1. Exact Repository Statistics (Non-Inflated Verified Counts)

| Codebase Boundary | Source Files | Total LOC | Language Breakdown (`LOC`) | Transferable Inclusion |
| :--- | :---: | :---: | :--- | :---: |
| **Clean-Room Transferable Core** (`apps/studio`, `apps/api`, `apps/worker`, `engines`, `packages`, `database`, `tests`, `scripts`) | **`148`** | **`24,740`** | Python: `19,485` · TSX: `2,539` · TS: `1,140` · SQL: `628` · JS: `365` · CSS: `246` · JSX: `245` · PS1: `42` · Shell: `38` · HTML: `12` | **INCLUDED (Schedule A)** |
| **Legacy Phase-01 Frontend Tier** (`apps/dashboard`, `apps/website`) | `58` | `9,469` | JSX: `9,061` · JS: `297` · CSS: `82` · HTML: `29` | Route-split legacy UI; excluded from clean-room minimal `apps/studio` core unless buyer selects legacy marketing UI |
| **Quarantined Legacy (`apps/brand-studio/`)** | `21` | `5,626` | TSX: `2,597` · TS: `2,717` · SQL: `158` · CSS: `135` · HTML: `19` | **STRICTLY EXCLUDED (Quarantined)** |

### Subsystem Architecture Counts (Verified)
- **Applications (`apps/`):** `3` active/legacy frontends/workers (`apps/studio` clean-room React 18 UI, `apps/api` FastAPI REST backend, `apps/worker` async background executor) + `2` Phase-01 frontends (`apps/dashboard`, `apps/website`) + `1` quarantined (`apps/brand-studio`).
- **Shared Packages (`packages/`):** `4` clean-room `@creator-engine/*` workspaces (`shared-contracts`, `scene-engine`, `brand-engine`, `sdk`) + legacy `packages/shared`, `packages/ui`.
- **Core Engines (`engines/`):** `15` subdirectories (`audio_analysis`, `campaign`, `captions`, `clipping`, `enhancement`, `intelligence`, `media`, `orchestration`, `quality`, `reflow`, `reframing`, `rendering`, `scene_analysis`, `shared_contracts`, `transcription`).
- **OpenAPI HTTP Surface:** **`80` unique API paths**, **`92` total HTTP operations** (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`) across `/api/v1/*` (`14` endpoint modules + `/health`, `/ready`, `/`).
- **Database Schema:** **`38` SQLAlchemy ORM tables** (`39` runtime SQLite tables including `alembic_version`), `3` Alembic migrations (`0001_unified_core_baseline` -> `0002_creative_production` -> `0003_workflow_batch_automation`), plus historical SQL baseline files (`database/migrations/001..003`).
- **Automated Verification Counts:**
  - `python -m pytest --ignore=_backups -q`: **`48 passed, 1 skipped, 1 warning`** (`173.08s`, `2026-12-16`)
  - `node scripts/test-runner.js`: **`93 Passed, 0 Failed`** (`2026-12-16`)
  - `node tests/test_ts_contracts.mjs`: **Passed** (`SceneGraph v1.0 & BrandDNA v1.0`, `2026-12-16`)
  - `npm run typecheck:studio`: **5/5 workspaces clean** (`0` TS errors, `2026-12-16`)
- **CycloneDX 1.5 Dependencies:** `358` components in `SBOM_RELEASE_RC1.cdx.json` (`81` Python distributions + `251` root monorepo Node entries + `12` media/codec runtime entries + workspace metadata, excluding `346` quarantined `apps/brand-studio` Node packages).

---

## 2. Qualitative Engineering Evaluation

| Dimension | Assessment | Evidence & Concrete Observations |
| :--- | :---: | :--- |
| **Separation of Concerns** | **Strong** | Pure math/domain engines (`engines/reflow`, `engines/quality`, `engines/campaign`) run independently of HTTP frameworks and persist cleanly via FastAPI endpoints (`apps/api/app/api/v1/endpoints/*`). |
| **Type Safety & Schema Parity** | **Strong** | SceneGraph v1.0 & BrandDNA v1.0 schemas validated in both Python Pydantic and TypeScript `@creator-engine/*` packages (`test_ts_contracts.mjs`). Zero TS errors under strict mode. |
| **Clean-Room Isolation** | **Verified** | Zero `@hatch` references exist in application/UI/engine/package/test files; only `1` protective filter string (`"@hatch/" in bom_ref`) appears inside `scripts/build_release_rc.py`. |
| **Code Hygiene & Technical Debt** | **Good** (`0` `TODO`/`FIXME` hits) | Zero lingering `TODO`/`FIXME` comments inside clean-room core. Main technical debt: (1) batch & video composition jobs run synchronously or in-process async tasks rather than horizontal Celery/Redis workers at high load; (2) `apps/dashboard` holds legacy mocked views (`MultiPublishing.jsx`, static `DashboardOverview`) separated from clean-room `apps/studio`; (3) **`apps/api/requirements.txt` omitted `httpx`, `numpy`, and `opencv-python`** until remediated during Day 12 independent install verification. |
| **Error Handling & AI Honesty** | **Strong** | Global JSON error handler hides raw stack traces while logging `request_id`; `provider_registry.py` raises `AIProviderUnavailableError` instead of silently faking generative AI when Ollama/BYOK/Gemini are unconfigured. |
| **Test & Migration Discipline** | **Strong** | All migrations reversible (`0001..0003`), security matrix isolates 4 synthetic users/tenants (`test_security_matrix.py`), `10/10` DAG soak run stays `< 64 MB` traced RAM delta. *(1 pytest test cleanly skipped where local Playwright browser binary is not installed offline — `CB-07`.)* |

---

## 3. Identified Remediations & Remaining Technical Debt Register
1. **FIXED IN DAY 12 (`apps/api/requirements.txt`):** Added explicit core engine dependencies (`httpx>=0.28.1`, `numpy>=2.0.0`, `opencv-python>=4.10.0`, `pytest>=8.0.0`) and documented optional AI wheels (`scenedetect`, `faster-whisper`, `av`) so clean-virtualenv installation no longer fails on `engines/` imports.
2. **FastAPI `app.main` Route Introspection Quirk:** In FastAPI `0.163.1`, calling `len(app.routes)` prior to `app.openapi()` counts `_IncludedRouter` wrappers (`6`) rather than expanded operations (`80` paths / `92` HTTP operations) — documented so `run_benchmarks.py` buyers aren't misled by `route_count: 6`.
3. **UI Unification Gap:** Clean RBAC-hardened `/api/v1/clipping/*` backend exists without a mounted React tab in clean-room `apps/studio/src/App.tsx`.
