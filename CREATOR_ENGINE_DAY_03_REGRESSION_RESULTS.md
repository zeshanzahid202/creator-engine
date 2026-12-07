# CREATOR ENGINE — DAY 3 REGRESSION & VERIFICATION RESULTS

**Date:** December 7, 2026  
**Branch:** `dev/acquisition-mvp`  
**Execution Policy:** Sequential execution on `Intel i5-8350U`, `8,035.2 MB` total RAM (`scratch/run_day3_regression.py`). Original databases untouched.

---

## 1. Test Classification & Sequential Regression Results

### A. Static / Build & File-Existence Checks
| Check | Command | Exit Code | Duration | RAM Free / CPU | Observed Result |
| :--- | :--- | :---: | :---: | :---: | :--- |
| TypeScript Check | `npm --prefix apps/brand-studio run typecheck` | `0` | `27.00s` | `993.9 MB` / `79%` | **PASSED** (`0` errors). |
| Brand Studio Build | `npm --prefix apps/brand-studio run build` | `0` | `10.42s` | `1,033.1 MB` / `80%` | **PASSED** (`83` modules, `0` warnings, built in `5.48s`). |
| Website Build | `npx --workspace=apps/website vite build --outDir <scratch>` | `0` | `22.55s` | `976.4 MB` / `43%` | **PASSED** (`1,599` modules, `265.08 kB` JS, `38.16 kB` CSS). |
| Dashboard Build | `npx --workspace=apps/dashboard vite build --outDir <scratch>` | `0` | `32.58s` | `520.0 MB` / `99%` | **PASSED (Warn)** (`2,036` modules, `824.63 kB` JS; >500 kB chunk warning). |
| File-Existence Suite | `node scripts/test-runner.js` | `0` | `0.50s` | `1,005.3 MB` / `63%` | **93 PASSED, 0 FAILED** (`[WARN]` live `:8000` probe when stopped). |

### B. Unit, Rendering, Integration & Security Suites (`pytest --ignore=_backups -v`)
- **Discovery (`pytest --ignore=_backups --collect-only`):** `RC=0` (`8 tests collected in 6.45s`).
- **Execution (`pytest --ignore=_backups -v`):** `RC=0` (`7 passed, 1 skipped, 2 warnings in 100.82s`):
  - `apps/api/tests/test_api_v1.py::test_api_v1_live`: **SKIPPED** (`RUN_LIVE_API_TESTS != "1"`; preserves legacy deleted `/media/` and `/jobs/` assertions honestly without mocking).
  - `tests/test_engine_rendering.py::test_rendering_engine`: **PASSED** (all 7 video rendering capabilities verified).
  - `tests/test_phase3_api.py::test_phase3_video_pipeline`: **PASSED** (isolated temp DB & worker pipeline: 12 Phase 3 video checks).
  - `tests/test_phase4_ai.py::test_phase4_ai_pipeline`: **PASSED** (AI preprocessing/scoring/dedup + explicit `TranscriptionUnavailableError` + in-process clipping API).
  - `tests/test_security_matrix.py` (4 functions): **4/4 PASSED** (Auth/JWT matrix, Tenant Isolation/Clipping/Notifications/RBAC, Worker/Path/AI Fallback, Brand Studio Auth/Isolation/CSV/Render).

### C. Service Startup & Fail-Closed Probes (`127.0.0.1` Isolated)
| Service | Probe | Observed Outcome |
| :--- | :--- | :--- |
| FastAPI (no `SECRET_KEY`) | `uvicorn app.main:app --port 8013` | **PASSED Fail-Closed (`RC=3`)** (`RuntimeError` startup halt). |
| FastAPI (valid secret) | `GET /api/v1/health` & unauth `GET /api/v1/auth/me` | **PASSED** (`200` healthy, `401` on `/auth/me`, `6.70s`). |
| Background Worker | `python -m apps.worker.main` | **PASSED** (`ALIVE_AT_3.5S=True`). |
| Brand Studio Server | `GET /api/health` & unauth `POST /actions` | **PASSED** (`200` `"isolation":"local-only-authenticated"`, `401` on `/actions`, `11.73s`). |

---

## 2. Database Integrity (All 5 Baseline Files SHA-256 Parity)

| File | Day 1 Baseline SHA-256 | Post-Day-3 SHA-256 | Match |
| :--- | :--- | :--- | :---: |
| `storage/unierax.db` | `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` | `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` | **TRUE** |
| `storage/temporary/audit_isolated_test.db` | `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` | `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` | **TRUE** |
| `apps/brand-studio/app.db` | `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` | `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` | **TRUE** |
| `apps/brand-studio/app.db-shm` | `fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb` | `fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb` | **TRUE** |
| `apps/brand-studio/app.db-wal` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | **TRUE** |

*(Discrepancy Explanation: Day 1 recorded all 5 database/WAL files above; Day 2 recorded only the 3 `.db` main files in its summary script. All 5 remain 100% unmodified.)*

---

## 3. Baseline Comparison (Day 1 -> Day 2 -> Day 3)

| Metric | Day 1 Baseline | Day 2 | Day 3 |
| :--- | :--- | :--- | :--- |
| Brand Studio `typecheck` / `build` | Failed (`RC=1`) | Fixed & Passed (`RC=0`) | Passed (`RC=0`) w/ JWT auth |
| `pytest --collect-only` | Failed (`ConnectionRefusedError`) | Passed (`2` collected) | Passed (`8` collected) |
| `pytest -v` | Blocked | `1 passed, 1 skipped` | `7 passed, 1 skipped` |
| Critical / High Security Vulns | `5 Critical, 4 High` | `5 Critical, 4 High` | **`0` open code Critical/High** *(Brand Studio app layer still isolated pending Hatch ToS IP clearance)* |
| Secret Scan Hits | `0` | `0` | `0` |
| RAM Range (`8,035.2 MB` total) | `463.4 MB` free peak | `673.6–1,099.9 MB` free | `520.0–1,033.1 MB` free (`99%` CPU peak during Dashboard Vite build) |
