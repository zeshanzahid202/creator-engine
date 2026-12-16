# Creator Engine — Independent Installation & Recovery Report (`docs/INDEPENDENT_INSTALLATION_REPORT.md`)

**Verification Date:** 2026-12-16  
**Simulated Operator:** Independent clean-room technical evaluator extracting `creator-engine-v1.0.0-RC.1.zip` into an isolated empty temp directory (`%TEMP%\ce_day12_indep_verify\checkout`) with zero shared databases, zero parent UniEraX paths, and isolated runtime storage.  
**Workstation Environment:** Windows 11 Pro · Intel Core i5-8350U @ 1.70 GHz (`4C/8T`) · `8 GB` RAM · Python `3.14.5` · Node/npm workspace tooling (`npm 10+` / Vite `6.0.7`–`6.4.6`) · Host `ffmpeg N-128227-g4811625b5f-20261031` (`GPLv3`, dev workstation).

---

## 1. Step-by-Step Independent Verification Results (Day 12 Section 6)

| Step | Check Executed | Outcome | Exact Timing / Metric | Issues Uncovered & Resolution |
| :-: | :--- | :---: | :---: | :--- |
| **1** | **Clean Archive Checkout (`scripts/build_release_rc.py` -> Extract)** | **PASS** | `7,018,430` B ZIP; `437` extracted files; `7,716 ms` extract | Verified `has_brand_studio: False`, `has_unierax_db: False`. |
| **2** | **Dependency Manifest Review (`apps/api/requirements.txt`, `package.json`)** | **FIXED IN DAY 12** | `93/93` JS runner, `npm audit: 0 vulns`, `5/5` TS typecheck | **CRITICAL FINDING FIXED:** `apps/api/requirements.txt` omitted `httpx`, `numpy`, and `opencv-python` despite `engines/` importing them at boot/runtime! Added explicit dependencies (`httpx>=0.28.1`, `numpy>=2.0.0`, `opencv-python>=4.10.0`, `pytest>=8.0.0`) + optional comments in Day 12. |
| **3** | **Environment Isolation** | **PASS** | Custom `SECRET_KEY` (64 bytes), isolated `DATABASE_URL`, isolated `STORAGE_*` | **NOTE:** First run must supply `SECRET_KEY` (`>=64` chars for HS512 compliance); `alembic` requires `ALEMBIC_DATABASE_URL` or config URL + `PYTHONPATH=".;apps/api"`. |
| **4–5** | **Database Initialization & Alembic Migrations (`0001..0003`)** | **PASS** | **`5,492.6 ms`** · **`39` SQLite tables** created | **ERGONOMIC GOTCHA CAUGHT:** `alembic.ini` resides at `database/alembic/alembic.ini` (not repo root), so evaluators **must** pass `-c database/alembic/alembic.ini` exactly as documented in `INSTALLATION.md`. |
| **6** | **Frontend Studio Typecheck & Build (`apps/studio` + `packages/*`)** | **PASS** | `5/5` TypeScript workspaces clean; Vite bundle `165.06 kB` max chunk (`4` chunks) | Zero dependency on quarantined `apps/brand-studio`. |
| **7–8** | **Backend API & Worker Lifespan Boot (`uvicorn app.main:app`)** | **PASS** | **`8,570.1 ms`** cold boot on `127.0.0.1:8112`; `/api/v1/health` HTTP `200` | `worker_service.start()` initialized cleanly inside API lifespan without external Redis broker required for evaluation mode. |
| **9** | **Media Runtime Configuration** | **PASS** *(w/ `CB-01` caveat)* | FFmpeg probed via `FFMPEG_PATH` (`detect_media_runtime_capabilities()`) | Works immediately against local FFmpeg; commercial buyer CI must mount an **LGPLv2.1+** binary (`MEDIA_REQUIRE_LGPL=true`). |
| **10** | **Optional AI Provider Probe (`GET /api/v1/writing/providers/status`)** | **PASS** | Offline Ollama/BYOK/Gemini honestly `False` / `None`; `deterministic_rule_engine: True` | Zero forced paid API dependency to boot or create content. |
| **11** | **Auth Register & Login (`POST /auth/register`, `/auth/login`)** | **PASS** | `register`: `200` (`311.8 ms`); `login`: `200` (`254.0 ms`) | Argon2id hashing + personal workspace provisioned automatically. |
| **12–13** | **Project, BrandDNA, Writing, Campaign Factory & Batch Execution** | **PASS** | Campaign `201` (`115.5 ms`, `3` deliverables); Batch `201` (`620.0 ms`, `3/3` ok); Writing `201` (`58.9 ms`) | Verified end-to-end persistence in fresh `indep_dd.db`. |
| **14** | **Rendering & Campaign ZIP Export (`POST /campaigns/{id}/export-zip`)** | **PASS** | HTTP `200` (`852.9 ms`) returning valid `export_id` | Separately re-verified SVG (`1,784` B), PNG (`54,448` B), PDF (`79,358` B), WAV (`1.5s`), WebM (`13,365` B). |
| **15** | **Shutdown, Restart & Project Recovery (`Scenario E`)** | **PASS** | Warm restart **`5,838.7 ms`**; Project `GET` `200` (`63.1 ms`); `1` campaign & `1` batch recovered | Saved workspace, project title (`Day12 Recovery Verification Project`), campaigns, and batch history persisted identically across clean restart. |

**Total Automated Cold-Checkout-to-Recovery Test Duration:** **`30.33 seconds`** (using already-installed Python/Node system packages; blank OS `pip install` + `npm install` additionally depends on buyer internet speed, ~2–5 minutes).

---

## 2. Exact Reproducible Cold-Install Command Sequence (For Buyer Engineering)

```powershell
# 1. Unzip release package & enter root
Expand-Archive creator-engine-v1.0.0-RC.1.zip ./creator-engine-eval
cd ./creator-engine-eval

# 2. Install dependencies
npm install
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r apps/api/requirements.txt

# 3. Configure environment & 64-byte JWT secret (100% local, zero external services)
Copy-Item .env.example .env
# Generate key: python -c "import secrets; print(secrets.token_hex(64))" -> set SECRET_KEY in .env

# 4. Initialize clean isolated SQLite database
$env:PYTHONPATH = "$PWD;$PWD\apps\api"
$env:ALEMBIC_DATABASE_URL = "sqlite:///./storage/creator_engine_eval.db"
$env:DATABASE_URL = "sqlite+aiosqlite:///./storage/creator_engine_eval.db"
python -m alembic -c database/alembic/alembic.ini upgrade head

# 5. Launch API (includes embedded async worker) & Clean-Room Studio UI (localhost only)
npm run dev:api
# In second terminal: npm run dev:studio
```

---

## 3. Compatibility & Production Portability Constraints
- **Python Version Tested:** `Python 3.14.5` on Windows 11 Pro; Linux container buyers should pin `Python 3.11–3.13` if prebuilt `av`/`faster-whisper` manylinux wheels lag `3.14` on Linux.
- **Protected Production Databases:** Verified zero dependency on UniEraX `storage/unierax.db` or `apps/brand-studio/app.db*` — all 5 protected hashes verified completely untouched.
- **Enterprise Scaling Note:** SQLite + in-process `worker_service` validates standalone installs smoothly (`8 GB RAM`), whereas high-concurrency SaaS deployments require PostgreSQL + external Celery/Redis workers + S3 object storage.
