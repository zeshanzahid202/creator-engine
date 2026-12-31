# Creator Engine — Clean Handover Manifest (`HANDOVER_MANIFEST.md`)

**Status:** Phase 6 — Exclusive one-buyer buyout handover package specification  
**Branch / Base:** `chore/phase6-packaging-licensing-transfer` (base `1b640e33d52345288187ad455493ed8845543979`)  
**Parent-Company Rule:** **UniEraX and every other UniEraX product are NEVER included.**

---

## 1. Handover Perimeter

| Tier | Paths | Default Transfer Action |
| :--- | :--- | :--- |
| **INCLUDED (`INCLUDE`)** | `apps/studio/`, `apps/website/`, `apps/api/`, `apps/worker/`, `apps/desktop/`, `packages/shared-contracts/`, `packages/scene-engine/`, `packages/brand-engine/`, `packages/sdk/`, `packages/python-sdk/`, `packages/ui/` (`SHARED-DEPENDENCY`), `engines/`, `database/`, `docker/Dockerfile.lgpl-ffmpeg`, `infrastructure/`, `scripts/` (excl. legacy migrations), `tests/`, `docs/sale/`, `THIRD_PARTY_NOTICES.md`, `SBOM_*.cdx.json`, `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md` | **Transfer to buyer** |
| **ARCHIVE (`ARCHIVE-SOURCE-ONLY`)** | `apps/dashboard/`, `packages/shared/`, `scripts/migrate_phase3_db.py`, `scripts/migrate_phase4_db.py` | **Withhold by default** unless explicitly requested in the sale agreement |
| **EXCLUDED (`EXCLUDE-FROM-DEAL`)** | `apps/brand-studio/`, `_backups/`, `_quarantine/`, `research/repositories/`, `storage/*.db*`, `storage/uploads/*`, `.env*`, `dist_rc/` | **NEVER transfer** |

---

## 2. Source Delivery Recommendation

| Option | Pros | Risks | Recommendation |
| :--- | :--- | :--- | :--- |
| **A. Clean Archive Snapshot (`.zip` / `.tar.gz` of included paths from committed HEAD)** | Zero historical secrets/UniEraX drafts; excludes `apps/brand-studio/`, `_backups/`, `_quarantine/`, and `research/` cleanly | Loses git commit provenance | **RECOMMENDED** for cleanest legal separation |
| **B. Full Git Bundle / History** | Preserves engineering commit log (`STEP_01`–`STEP_30`, Phases 4–6) | History contains `apps/brand-studio/` commits, legacy `UniEraX` branding, and old dev references | Provide **only** if buyer explicitly requires audit history under NDA after legal sign-off |

*(Verified current tree & history secret scan: zero `.env`, `.db`, `.sqlite`, `.pem`, or `.key` files tracked; only fake test fixture in `tests/test_step28_hardening_gate.py:26,28`.)*

---

## 3. Seller-Data Exclusion Proof

- Verified **ZERO** tracked `.env`, `.db`, `.sqlite`, `.pem`, `.key`, `.exe`, `.dll`, `.so`, `.dylib`, `.wasm`, or `.bin` files in git.
- Verified `dist_rc/desktop-win/win-unpacked/resources/` contains **ZERO** matches for `brand-studio`, `dashboard`, `.env`, `.db`, `.sqlite`, `_backups`, `_quarantine`, or `research`.
- **Existing pre-Phase-4 desktop RC artefact checksums (reference only — rebuild from final release commit before signing):**
  - `Creator Engine-v1.1.0-RC.3-win-x64.exe` — `99 MB` — **UNSIGNED** (Windows SmartScreen warning expected) — `SHA256: C115B4064FBE26FE57A496FC3C3E5529E0D6271FF383C0F4610EDEB5A06AB531`
  - `Creator Engine-v1.1.0-RC.3-win-x64.exe.blockmap` — `0.1 MB` — `SHA256: 607500EE01DF5A658EF9BA630851A7344EA4E34A81EC7B724D941C5EEEAC5757`

---

## 4. Buyer First-Run Runbook (Clean Machine)

### Prerequisites
- Node.js `v20+` LTS & `npm 10+` (dev tested on Node `v24.18.1`)
- Python `3.11`–`3.14` (dev tested on Python `3.14.5`)
- FFmpeg & FFprobe on `PATH` (use an audited **LGPLv2.1+** build for commercial redistribution; host dev build is GPLv3)
- 8 GB RAM minimum (tested on Intel i5-8350U / Windows 10/11 x64)

### Setup & Start Sequence
```powershell
# 1. Install workspace npm dependencies (do NOT install apps/brand-studio)
npm install

# 2. Install Python API & engine dependencies
pip install -r apps/api/requirements.txt

# 3. Configure environment (copy placeholder template and generate real SECRET_KEY)
Copy-Item apps/api/.env.example .env
python -c "import secrets; print(secrets.token_hex(64))"
# Paste generated hex into SECRET_KEY= in .env; keep ALLOW_PUBLIC_REGISTRATION=false

# 4. Run Alembic database migrations (creates 43 SQLite tables: 42 app + alembic_version)
$env:PYTHONPATH = "$PWD;$PWD\apps\api"
$env:ALEMBIC_DATABASE_URL = "sqlite:///./storage/creator_engine_local.db"
$env:DATABASE_URL = "sqlite+aiosqlite:///./storage/creator_engine_local.db"
python -m alembic -c database/alembic/alembic.ini upgrade head

# 5. Provision local operator account (min 10-char password; public signup is disabled)
python scripts/create_operator.py --email operator@local.test --name "Local Operator"

# 6. Start included perimeter (Website :3000, Studio :3002, FastAPI :8000)
npm run dev:full

# 7. Verify health & tests
curl http://127.0.0.1:8000/api/v1/health
npm test
npm run typecheck
npm run build
```

### Adding Buyer-Owned AI Provider Keys
- Open Studio (`http://127.0.0.1:3002`) → **16. Providers & Vault** (keys are Fernet-encrypted locally in SQLite; zero seller keys required).

### Backup & Restore
- Stop API/worker, back up the SQLite DB file and `MEDIA_STORAGE_ROOT` (`uploads/`, `previews/`, `exports/`), or export individual projects as portable `.ceproj` bundles via the Project Launcher.
