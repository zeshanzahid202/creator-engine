# Creator Engine — Final Release Candidate Test Report (`docs/FINAL_TEST_REPORT.md`)

**Test Date:** 2026-12-15  
**Target Version:** `Creator Engine v1.0.0-RC.1` (Internal Release Candidate)  
**Environment:** Windows 11 Pro, Intel i5-8350U, 8 GB RAM, Python `3.14.5`, Node.js / Vite `v6.4.6`, FFmpeg `N-128227`  
**Isolated Test Guarantee:** All Python, Alembic, API, Clean-Install, and Browser tests ran against isolated temporary SQLite databases (`tmp_path` / `%TEMP%`). All 5 protected repository databases & WAL files remain bit-for-bit untouched.

---

## 1. Automated Command Results Matrix

| Verification Command | Exit Code | Result Summary | Coverage Highlights |
| :--- | :---: | :--- | :--- |
| `python -m pytest --ignore=_backups -v` | **`0`** | **`48 passed, 1 skipped` (`test_api_v1_live`), `0 failed`, `1 warning` (`PyJWT` 48B key in test)** | Alembic `0001..0003` (`39` tables), BrandDNA, SceneGraph, Day 5 E2E, Day 6 Workflows/Batch/Audio/Video, Day 7 Scenarios A–D + 10-run Soak + RC Exclusion, Media Runtime, Phase 3/4, Security Matrix |
| `npm run typecheck` | **`0`** | **6/6 TS configs passed** | `studio`, `shared-contracts`, `scene-engine`, `brand-engine`, `sdk`, plus quarantined `brand-studio` client+server |
| `npm run build:studio` | **`0`** | **Built in `11.59s`** | `4` chunks; initial entry `169.02 kB` (`53.67 kB` gzip) |
| `npm run build:dashboard` | **`0`** | **Built in `1m 54s`** | `25` lazy chunks; initial entry `265.77 kB` (`79.44 kB` gzip), largest chunk `405.74 kB`, **`0` size warnings** |
| `npm run build:website` | **`0`** | **Built in `50.58s`** | Production bundle `282.79 kB` (`79.12 kB` gzip) |
| `npm run build:brand-studio` | **`0`** | **Passed** | Isolated reference bundle `359.75 kB` |
| `node tests/test_ts_contracts.mjs` | **`0`** | **Passed** | Runtime JS verification of `SceneGraph v1.0` & `BrandDNA v1.0` contracts |
| `node scripts/test-runner.js` | **`0`** | **`93 Passed, 0 Failed`** | Directory layout, SQL schemas, video/worker modules, bundle outputs, security checks (expected `[WARN]` on offline `:8000` probe when server stopped) |
| `npm audit` & `npm --prefix apps/brand-studio audit` | **`0`** | **`0` vulnerabilities** | Clean across both npm dependency trees |
| Clean-Install RC Archive Verification (`task-1905`) | **`0`** | **`CLEAN_INSTALL_VERIFIED=TRUE`** | Extracted `creator-engine-v1.0.0-RC.1.zip` -> `npm ci --prefer-offline` -> `typecheck:studio` -> `build:studio` -> `create_acquisition_demo.py` (`39` tables + full exports) |
| `git grep -i "@hatch"` (clean-room check) | **`1`** | **`0` matches** | Confirms zero Hatch-origin imports in `apps/studio`, `packages`, `engines`, `apps/api` |
| Secret Scan (git tree & commit history patterns) | **`1`** | **`0` secret hits** | Scanned for `AIza`, `sk-`, `ghp_`, `PRIVATE KEY` without exposing values |

---

## 2. Live Browser End-to-End QA (`http://127.0.0.1:3012` vs `127.0.0.1:8000`)

- **Day 6 + Day 7 Authenticated Walkthroughs:**
  - Registered & signed in cleanly (`0` console errors, `0` HTTP 500s across `50` live API calls in Day 7 run).
  - Verified **Overview** (`API Status: healthy`, Create Project, `Light Theme` / `Dark Theme`), **BrandDNA Studio** (`16.61:1` contrast), **Campaign Factory** (`3` channels + `364.5 KB` ZIP export), **Design Studio** (`Auto-Fix QG`, `Save Revision`, `Duplicate`, `JSON Backup`, `Restore JSON` control, `PNG 54.3 KB` / `PDF 101.5 KB` / `SVG 1.7 KB` downloads), **Workflow DAG** (`7/7` steps + ZIP), **Batch Automation** (`3/3` + Bulk ZIP), **Writing Studio** (`Brand Check: Compliant`), and **Assets, Audio & Video** (`Fade-In/Out`, `Analyze Waveform`, `Video Timeline Studio` with `Image Overlay` & `Audio Track` selectors).

---

## 3. Protected Database Integrity Verification

| File | Verified SHA-256 | Match vs Day 1 |
| :--- | :--- | :---: |
| `storage\unierax.db` | `425747f6da5380ac1a3a943e6eeaa9d3c37a30d755a86d4c4c3196492ed25f26` | **Exact Match** |
| `storage\temporary\audit_isolated_test.db` | `11ffdd33c5a89d2e392fc8904aa5adcc98481c85b6a8f950e6a78c2d584d0f92` | **Exact Match** |
| `apps\brand-studio\app.db` | `99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d` | **Exact Match** |
| `apps\brand-studio\app.db-shm` | `fd4c9fda9cd3f9ae7c962b0ddf37232294d55580e1aa165aa06129b8549389eb` | **Exact Match** |
| `apps\brand-studio\app.db-wal` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b55` | **Exact Match** |
