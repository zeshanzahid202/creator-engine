# CREATOR ENGINE — DAY 4 REGRESSION & VERIFICATION RESULTS

**Date:** December 8, 2026  
**Branch:** `dev/acquisition-mvp`  
**Execution Model:** Strict sequential execution (`i5-8350U`, `8 GB` RAM, PKR 0)

---

## 1. Summary Table Across Check Categories

| Check Category | Target / Scope | Outcome | Details |
| :--- | :--- | :---: | :--- |
| **Pytest Full Suite** | `pytest --ignore=_backups -v` | **`34 passed, 1 skipped`** (`RC=0`, `74.99s`) | Exact breakdown below; `test_api_v1_live` skipped intentionally without bound server. |
| **TypeScript Typecheck (Studio Core)** | `npm run typecheck:studio` | **PASSED** (`RC=0`) | `@creator-engine/studio`, `@creator-engine/shared-contracts`, `@creator-engine/scene-engine`, `@creator-engine/brand-engine`, `@creator-engine/sdk` |
| **TypeScript Typecheck (Isolated Legacy)** | `npm --prefix apps/brand-studio run typecheck` | **PASSED** (`RC=0`) | `client/tsconfig.json` & `server/tsconfig.json` |
| **Production Build: Clean-Room Studio** | `npm run build:studio` | **PASSED** (`RC=0`, `1.78s`) | `30 modules`, `dist/assets/index-Crkdw5b7.js` (`155.36 kB`) |
| **Production Build: Website** | `npm run build:website` | **PASSED** (`RC=0`, `12.81s`) | `1607 modules`, `dist/assets/index-Bamod23i.js` (`282.79 kB`) |
| **Production Build: Dashboard** | `npm run build:dashboard` | **PASSED** (`RC=0`, `19.29s`) | `2045 modules`, `dist/assets/index-mcrasHMV.js` (`842.49 kB`) |
| **Production Build: Isolated Brand Studio** | `npm run build:brand-studio` | **PASSED** (`RC=0`, `8.17s`) | `83 modules`, `dist/assets/index-gxgP7xPW.js` (`359.75 kB`) |
| **TS Contract Execution Tests** | `node tests/test_ts_contracts.mjs` | **PASSED** (`RC=0`) | Verified TypeScript `validateSceneGraph`, `validateBrandDNA`, `contrastRatio`, `findRestrictedTerms`, and invalid rejections via `esbuild`. |
| **Repo Smoke Checks** | `node scripts/test-runner.js` | **`93 Passed, 0 Failed`** (`RC=0`) | Structural/file-existence & bundle check (`WARN` only for intentionally offline `localhost:8000` live server check). |
| **Security Audits (`npm audit`)** | Root & `apps/brand-studio` | **`0` vulnerabilities** (`RC=0` each) | `react-router-dom@7.18.7` patched cleanly in root workspaces. |
| **Isolated FastAPI `/health` Probe** | Temp SQLite `TestClient` | **`HTTP 200 OK`** (`RC=0`) | Verified `media_runtime` status & worker lifecycle start/stop. |
| **Clean-Room Isolation & Secret Scan** | `apps/studio` & `packages/*` + repo text | **`0` violations, `0` secret hits** | Zero `@hatch/space-sdk` or `apps/brand-studio` references in clean-room targets. |
| **Original DB & WAL SHA-256 Parity** | All 5 baseline DB files | **100% EXACT MATCH** | Zero original database or WAL/SHM mutation during Day 4 work. |

---

## 2. Pytest Test Breakdown (`35` Collected Tests)

| Test File | Scope / Category | Count & Outcome |
| :--- | :--- | :---: |
| `tests/test_media_runtime.py` | Unit + Integration (FFmpeg config, fail-closed missing paths, license policy, VP9/Opus WebM render) | **5 PASSED** |
| `tests/test_engine_rendering.py` | Integration (All 7 rendering capabilities w/ synthetic media) | **1 PASSED** |
| `tests/test_phase3_api.py` | Integration (Phase 3 video pipeline via FastAPI `TestClient`) | **1 PASSED** |
| `tests/test_phase4_ai.py` | Integration (Phase 4 Faster-Whisper & PySceneDetect AI pipeline) | **1 PASSED** |
| `tests/test_security_matrix.py` | Security Matrix (JWT, Argon2id, IDOR, path containment, Brand Studio auth isolation) | **4 PASSED** |
| `tests/test_scene_graph_v1.py` | Schema & Negative Invariants (`SceneGraph v1.0` positive + all 8 rejection classes) | **17 PASSED** |
| `tests/test_brand_dna_v1.py` | Schema & Governance (`BrandDNA v1.0` deterministic vs advisory split + contrast/lexical checks) | **4 PASSED** |
| `tests/test_alembic_migrations.py` | Migration Integration (`upgrade head` -> `downgrade base` -> `upgrade head` on isolated `tmp_path` DB) | **1 PASSED** |
| `apps/api/tests/test_api_v1.py` | External Live Server Test (`test_api_v1_live`) | **1 SKIPPED** (no external live server started) |

---

## 3. Original Database Integrity Verification (Post-Regression)

| File | SHA-256 Digest (Identical to Day 3 & Pre-Day 4 Baseline) |
| :--- | :--- |
| `storage/unierax.db` | `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` |
| `storage/temporary/audit_isolated_test.db` | `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` |
| `apps/brand-studio/app.db` | `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` |
| `apps/brand-studio/app.db-shm` | `fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb` |
| `apps/brand-studio/app.db-wal` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
