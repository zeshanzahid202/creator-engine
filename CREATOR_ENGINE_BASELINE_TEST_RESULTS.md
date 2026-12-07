# CREATOR ENGINE — BASELINE TEST RESULTS (DAY 1)

**Date:** December 7, 2026  
**Execution Policy:** All runnable checks executed in isolated temporary scratch paths (`day1_verify/`) or clean temporary subdirs so original databases and files remained 100% untouched.

---

## 1. Command Execution Summary

| # | Check / Command | Status | Exit Code | Key Observed Output |
| :-: | :--- | :---: | :---: | :--- |
| 1 | `python tests/test_engine_rendering.py` | **PASSED** | `0` | **7/7 capabilities passed** (synthetic 3s 720p MP4: probe, thumbnail `16.8 KB`, 480p proxy `75.6 KB`, trim `1.5s`, 9:16 fit reframe `1080x1920`, 720p export `125.9 KB`). |
| 2 | `npx --workspace=apps/website vite build --outDir <scratch>` | **PASSED** | `0` | `1,599` modules transformed in `12.67s` (`265.08 KB` JS + `38.16 KB` CSS). |
| 3 | `npx --workspace=apps/dashboard vite build --outDir <scratch>` | **PASSED (w/ Warning)** | `0` | `2,036` modules transformed in `18.11s` (`824.80 KB` JS + `50.31 KB` CSS; Vite >500 KB chunk warning). |
| 4 | `npm run typecheck` (`apps/brand-studio`) | **FAILED** | `1` | Failed with dozens of `TS2307` (`Cannot find module '@hatch/space-sdk/client'`), `TS7006` (implicit `any`), `TS18046` (`unknown`), and `TS2322` errors. |
| 5 | `npm --prefix apps/brand-studio run build` | **FAILED** | `1` | Failed in `93ms`: Rollup failed to resolve `@hatch/space-sdk/client` from `client/src/main.tsx`. |
| 6 | `npm --prefix apps/brand-studio run start` (isolated `PORT=4013`, scratch DB/blobs) | **FAILED** | `1` | Crashed immediately: `Error [ERR_MODULE_NOT_FOUND]: Cannot find package '@hatch/space-sdk' imported from ...\server\src\actions.ts`. |
| 7 | `apps/api` Isolated Startup (`uvicorn app.main:app --port 8011`, scratch CWD/DB) | **PASSED** | `0` | Booted cleanly; `GET /api/v1/health` returned `HTTP 200` (`"status": "healthy"`, SQLite connected). Cleanly terminated. |
| 8 | `apps/worker` Isolated Startup (`python -m apps.worker.main`, scratch CWD/DB) | **PASSED** | `0` | Process stayed alive cleanly for 3s polling loop (`WORKER_ALIVE_AT_3S: True`), cleanly terminated. |
| 9 | `node scripts/test-runner.js` | **PASSED (w/ Live Warn)** | `0` | `93 Passed, 0 Failed` (filesystem/string existence checks only; live `:8000` health probe logged `[WARN]` because server wasn't running). |
| 10 | `python -m pytest --ignore=_backups --collect-only` | **FAILED (Collection Error)** | `2` | `apps/api/tests/test_api_v1.py` fails collection with `ConnectionRefusedError` because it calls `localhost:8000` at import time. With `test_api_v1.py` also ignored, pytest collects **1 test** (`test_engine_rendering.py`) because `test_phase3_api.py` and `test_phase4_ai.py` lack `test_*` function prefixes. |

---

## 2. Workstation Resource Readings During Baseline Verification

- **CPU:** Intel Core i5-8350U @ 1.70 GHz (4 Cores / 8 Logical) — observed **43%–84% CPU load** during Vite builds and background checks.
- **Memory (RAM):** `8,035.2 MB` total physical memory — **`463.4 MB` free RAM** observed during builds/checks.
- **Disk (`C:\`):** `51.23 GB` free after backup creation.

---

## 3. Known Failing / Broken Baseline Items Confirmed

1. **Brand Studio completely unrunnable/unbuildable** due to dangling `@hatch/space-sdk` Windows NTFS junction + strict TypeScript errors.
2. **Pytest suite broken out-of-the-box** (`test_api_v1.py` import-time network call + non-standard `run_all_tests` / `run_tests` function names in Phase 3 & Phase 4 test files + `test_api_v1.py` calling deleted `/media/` and `/jobs/` endpoints).
3. **Dashboard bundle bloat** (`824.80 KB` single JS chunk).
4. **Root `npm audit` failure** (2 `react-router` / `react-router-dom` advisories).
5. **Security & AI blockers carried forward from Audit Report** (passwordless login, `verify_signature: False`, default auth bypass, `/clipping/*` IDOR, `/notifications/` `NameError`, `FallbackProvider` fake transcripts, GPLv3 FFmpeg).
