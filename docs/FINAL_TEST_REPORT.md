# Creator Engine — Final Quality Assurance & Test Report (`docs/FINAL_TEST_REPORT.md`)

**Final Verification Date:** **2026-12-16 (Day 14)**  
**Target Version:** `Creator Engine v1.0.0-RC.1` (`Internal Release Candidate`, `dev/acquisition-mvp`)  
**Workstation Environment:** Windows 11 Pro · Intel Core i5-8350U (`4C/8T`, `1.70 GHz`), `8 GB` RAM · Python `3.14.5` · Vite `6.4.6` · FFmpeg `N-128227` (`GPLv3` local dev)  
**Isolation Guarantee:** All automated, migration, demo, and clean-install runs executed against isolated temporary SQLite DBs. **`5/5` protected repository DB/WAL SHA-256 hashes remain byte-identical.**

---

## 1. Day 14 Verified Command Execution Matrix

| Test / Verification Suite | Exact Command | Exit Code | Total / Passed / Failed / Skipped | Notes & Real Constraints |
| :--- | :--- | :---: | :---: | :--- |
| **Python Full Test Suite** | `python -m pytest -q` | **`0`** | `49 collected`: **`48 passed, 0 failed, 1 skipped`**, `1 warning` (`129.53s`) | Uses root `pytest.ini` (`norecursedirs = dist_rc _backups ...`). `1` skipped = offline Playwright Chromium smoke (`CB-07`). `1` warning = 48B HMAC test key in `test_security_matrix.py` (`SEC-01`). |
| **Monorepo Architecture & Sanity Runner** | `node scripts/test-runner.js` | **`0`** | **`93 passed, 0 failed`** | Validates directory structure, SQL DDL, worker/engine modules, bundles, & `.gitignore` security (`[WARN]` logged cleanly when `:8000` stopped). |
| **Python / TS Contract Parity** | `node tests/test_ts_contracts.mjs` | **`0`** | **Passed** | Validates cross-language JSON alignment for `SceneGraph v1.0` & `BrandDNA v1.0`. |
| **Clean-Room Strict TypeScript Check** | `npm run typecheck:studio` | **`0`** | **`5/5` workspaces passed** | `studio`, `shared-contracts`, `scene-engine`, `brand-engine`, `sdk` (`tsc --noEmit` clean). |
| **Production Bundle: Clean-Room Studio** | `npm run build:studio` | **`0`** | **Built in `1.88s`** | `4` chunks; main `index` JS `169.02 kB` (`53.67 kB` gzip). |
| **Production Bundle: Legacy Dashboard** | `npm run build:dashboard` | **`0`** | **Built in `35.31s`** | `25` chunks; initial `265.77 kB` (`79.44 kB` gzip), max chunk `405.74 kB`, zero Rollup warnings. |
| **Production Bundle: Product Website** | `npm run build:website` | **`0`** | **Built in `23.86s`** | Production bundle `282.79 kB` (`79.12 kB` gzip). |
| **Signature Production Workflow Demo** | `python scripts/create_acquisition_demo.py --out-dir ...` | **`0`** | **`Passed` in `36.11s`** | Migrations `0001..0003` -> `svg` (`1,784` B), `png` (`54,448` B), `pdf` (`79,358` B), `workflow_status: completed`, `batch_succeeded: 3/3`, `audio: 1.5s / 64 bins`, `video: 13,365 B WebM`. |
| **Independent Clean Checkout & Restart Recovery** | `verify_indep_install.py` (clean ZIP -> Alembic -> `uvicorn` -> E2E -> reboot) | **`0`** | **`Passed` in `56.93s`** | `448` files extracted (`has_brand_studio: False`, `has_unierax_db: False`), `39` SQLite tables (`10.18s`), Campaigns `201` + ZIP `200`, Batch `3/3`, Writing `201`, warm restart `11.28s` -> Project/Campaign/Batch recovered `200`. |
| **Performance Benchmarks** | `python tests/benchmarks/run_benchmarks.py` | **`0`** | **Completed** (`2026-12-16`) | `400`-op reflow `630.55 ms`, `7.01 MB` traced render RAM peak, WAV `426.53 ms`, SQLite `100` reads `13.97 ms`. |
| **Dependency Security Scan** | `npm audit --json` | **`0`** | **`0` vulnerabilities** | `0` info/low/moderate/high/critical across root npm tree. |
| **Clean-Room Release & Leak Audit** | `scripts/build_release_rc.py` + `scripts/assemble_acquisition_package.py` | **`0`** | **`0` leaks verified** | Verified `0` `.db`/`.env` secrets, `0` `@hatch` clean-room hits, `0` internal valuation docs inside buyer zip. |

---

## 2. Protected Original Database Checksums (Verified `2026-12-16` — `5/5` Byte-Identical)

| File | Verified SHA-256 (`Uppercase`) | Status vs Day 1 Baseline |
| :--- | :--- | :---: |
| `storage/unierax.db` | `425747F6DA5380AC1A3A943E6EEAA9D3C37A30D755A86D4C4C3196492ED25F26` | **Unchanged** |
| `storage/temporary/audit_isolated_test.db` | `11FFDD33C5A89D2E392FC8904AA5ADCC98481C85B6A8F950E6A78C2D584D0F92` | **Unchanged** |
| `apps/brand-studio/app.db` | `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D` | **Unchanged** |
| `apps/brand-studio/app.db-shm` | `FD4C9FDA9CD3F9AE7C962B0DDF37232294D55580E1AA165AA06129B8549389EB` | **Unchanged** |
| `apps/brand-studio/app.db-wal` | `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855` | **Unchanged** |

---

## 3. Known Testing Boundaries & Limitations
- **Offline Browser Binary (`CB-07`):** Playwright Chromium binary (`npx playwright install chromium`) is absent in this offline environment (`1` skipped test in pytest); Day 7 live WebView browser walkthrough (`0` console errors, `0` HTTP 500s) verified full UI parity externally.
- **OS Coverage:** Verified natively on Windows 11 Pro; Linux Docker container execution (and bare-metal PG + Celery/Redis load testing `>100` req/s) remain documented for buyer CI verification (`PKR 0` budget constraint).
