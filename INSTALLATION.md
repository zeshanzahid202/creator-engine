# Creator Engine — Clean Installation Guide (`INSTALLATION.md`)

**Target Release:** `v1.0.0-RC.1`  
**Verified Baseline:** Python `3.14.5`, Node.js `v20+`, npm `10+`, SQLite `aiosqlite`, Alembic `1.20.1`

---

## 1. System Prerequisites

1. **Node.js (v18+ / v20+ LTS recommended)** and `npm`.
2. **Python (3.11–3.14)** with `pip`.
3. **FFmpeg & FFprobe** on system `PATH` (or configure `FFMPEG_PATH` / `FFPROBE_PATH` in `.env`).
   > **Commercial Distribution Note:** For commercial builds, install an **LGPLv2.1+** compatible FFmpeg build rather than a `--enable-gpl --enable-version3` build and set `MEDIA_ALLOW_GPL_CODECS=false`.

---

## 2. Clean-Clone Dependency Setup

```bash
# 1. Install workspace npm dependencies (studio, dashboard, website, packages/*)
npm install

# 2. Install Python API & creative engine dependencies
pip install -r apps/api/requirements.txt

# Note: If Alembic/SQLAlchemy/PyAV/OpenCV are installed into a virtualenv:
# python -m venv .venv
# source .venv/bin/activate   (Windows: .venv\Scripts\Activate.ps1)
```

> **Note on Excluded `apps/brand-studio/` & Archived `apps/dashboard/`:** Do not run `npm install` inside `apps/brand-studio/` and do not include `apps/dashboard/` in buyer-facing demos or default build flows. Canonical product builds cover `apps/website/` + `apps/studio/` + `apps/api/`.

---

## 3. Environment Configuration

Copy `.env.example` to `.env` and set a strong `SECRET_KEY`:

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(64))"
```

Populate `SECRET_KEY=` with that generated hex value, keep `API_HOST=127.0.0.1` for local evaluation, and verify storage directories exist (`storage/uploads`, `storage/previews`, `storage/exports`, `storage/temporary`).

---

## 4. Database Initialization (Alembic `0001..0003`)

Initialize a clean local SQLite database without touching any external data:

```powershell
$env:PYTHONPATH = "$PWD;$PWD\apps\api"
$env:ALEMBIC_DATABASE_URL = "sqlite:///./storage/creator_engine_local.db"
python -m alembic -c database/alembic/alembic.ini upgrade head
```

This creates all **39 tables** (`alembic_version`, 27 baseline core tables, 8 creative production tables, and 3 workflow/batch automation tables).

---

## 5. Typecheck, Production Build & Test Verification

```powershell
# TypeScript contract & Clean-Room Studio check
npm run typecheck:studio

# Production Vite builds (included perimeter only, sequentially to respect 8 GB RAM systems)
npm run build:studio
npm run build:website

# Contract + Monorepo + Full Python test suite
node tests/test_ts_contracts.mjs
node scripts/test-runner.js
python -m pytest --ignore=_backups -v
```
