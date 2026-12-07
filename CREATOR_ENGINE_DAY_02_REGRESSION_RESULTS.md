# CREATOR ENGINE — DAY 2 SEQUENTIAL REGRESSION & VERIFICATION RESULTS

**Date:** December 7, 2026  
**Branch:** `dev/acquisition-mvp`  
**Execution Policy:** Strict sequential execution on existing hardware (`Intel i5-8350U`, `8,035.2 MB` total RAM). All runtime servers bound strictly to `127.0.0.1` using isolated scratch copies of databases and build output directories.

---

## 1. Sequential Regression Suite (`run_day2_regression.py`)

| # | Command / Check | Exit Code | Duration | Free RAM (MB) / CPU (%) | Observed Result |
| :-: | :--- | :---: | :---: | :---: | :--- |
| 1 | `npm --prefix apps/brand-studio run typecheck` | `0` | `13.20s` | `1,099.9 MB` / `52%` | **PASSED** (`tsc --noEmit` client + server strict check, 0 errors). |
| 2 | `npm --prefix apps/brand-studio run build` | `0` | `7.34s` | `1,028.0 MB` / `36%` | **PASSED** (`83 modules transformed`, built in `3.81s`, JS `359.91 kB`, CSS `30.24 kB`, 0 warnings). |
| 3 | `npx --workspace=apps/website vite build --outDir <scratch>` | `0` | `25.22s` | `1,092.0 MB` / `82%` | **PASSED** (`1,599 modules transformed`, built in `19.07s`, JS `265.08 kB`, CSS `38.16 kB`). |
| 4 | `npx --workspace=apps/dashboard vite build --outDir <scratch>` | `0` | `34.91s` | `932.0 MB` / `33%` | **PASSED (Warning)** (`2,036 modules transformed`, built in `27.54s`, JS `824.80 kB`, CSS `50.31 kB`; >500 kB chunk warning). |
| 5 | `python -m pytest --ignore=_backups --collect-only` | `0` | `8.07s` | `878.3 MB` / `34%` | **PASSED** (`2 tests collected in 4.15s`: `test_api_v1_live`, `test_rendering_engine`). |
| 6 | `python -m pytest --ignore=_backups -v` | `0` | `16.56s` | `1,099.9 MB` / `23%` | **1 PASSED, 1 SKIPPED** (`13.48s`): `test_rendering_engine PASSED`; `test_api_v1_live SKIPPED` (`RUN_LIVE_API_TESTS!=1`, notes legacy `/media/` & `/jobs/` checks). |
| 7 | `node scripts/test-runner.js` | `0` | `0.54s` | `1,069.9 MB` / `54%` | **93 PASSED, 0 FAILED** (`[WARN]` on live `localhost:8000` health probe because API server stopped between steps). |
| 8 | Brand Studio Isolated Startup (`127.0.0.1:4014`, scratch DB) | `200` | `10.14s` | — | **PASSED** (`GET /api/health` -> `{"status":"ok","app":"UniEraX Creator Engine (Brand Studio)","database":"bs_app.db"}`). Terminated cleanly. |
| 9 | FastAPI Isolated Startup (`127.0.0.1:8012`, scratch DB) | `200` | `8.67s` | — | **PASSED** (`GET /api/v1/health` -> `200` `"status":"healthy"`, SQLite connected). Terminated cleanly. |
| 10 | Worker Isolated Startup (`python -m apps.worker.main`, scratch) | Alive | `3.50s` | — | **PASSED** (`ALIVE_AT_3.5S=True`). Terminated cleanly. |

---

## 2. Targeted Day 2 Supplemental Verification

1. **Junction-Less Brand Studio Proof (`check_no_junction.py`):** Temporarily renamed `apps/brand-studio/node_modules/@hatch/space-sdk` aside:
   - `npm --prefix apps/brand-studio run typecheck` -> `RC=0`
   - `npm --prefix apps/brand-studio run build` -> `RC=0`
   - `npx --prefix apps/brand-studio tsx --tsconfig apps/brand-studio/server/tsconfig.json apps/brand-studio/server/src/actions.ts` -> `RC=0`
2. **Brand Studio 10-Workflow Isolated Verification (`127.0.0.1:4013`, scratch DB & blobs):**
   - API script (`verify_workflows.py`): **PASSED** all backend workflow chains including IHDR/SHA-256 PNG verify (`job-1.png`, `1080x1080`, `38,330 bytes`) and `buildExport` (`exportId=1`).
   - Live Browser UI (`127.0.0.1:4013/`): **PASSED** all 5 UI test areas with 0 console errors and 0 HTTP 4xx/5xx API errors, producing HTML5 Canvas PNG `job-2.png` (`1080x1350`, `124,088 bytes`, PNG header `\x89PNG\r\n\x1a\n`, SHA-256 `c4bf6e5d1bcaf1593008d161a78fb3f3e2d3a7b7668294400a039ef1bbc26868`) and `JSZip` archive `day2-recovery-launch-pack.zip` (`41,236 bytes`).

---

## 3. Original Database Integrity (SHA-256 Parity vs. Day 1 Baseline)

| Database File | Day 1 Baseline SHA-256 | Post-Day-2 SHA-256 | Match |
| :--- | :--- | :--- | :---: |
| `storage/unierax.db` | `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` | `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` | **TRUE** |
| `storage/temporary/audit_isolated_test.db` | `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` | `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` | **TRUE** |
| `apps/brand-studio/app.db` | `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` | `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` | **TRUE** |

---

## 4. Security & Resource Hygiene Checks

- **Secret Scan (`SECRET_SCAN_HITS`):** `0` secrets matched across scanned source, JSON, SQL, and Markdown files.
- **`npm audit --json`:** Root `1 high / 1 moderate` (`react-router` / `react-router-dom` `6.30.6`); `apps/brand-studio` `0` vulnerabilities.
- **Workstation RAM:** Start of Day 2 `673.6 MB` free (`54.19 GB` disk free); End of regression suite `900.0 MB` free (`8,035.2 MB` total).
