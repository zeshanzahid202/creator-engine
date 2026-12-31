# Creator Engine (`v1.0.0-RC.1`)

**Brand-Governed Creative Automation Infrastructure & Multi-Studio Production Platform**  
*Owned by UniEraX · Architecture Target: Independent Strategic Software & IP Acquisition*

---

## Core Architecture

Creator Engine combines a clean-room unified web studio (`apps/studio`), an async Python FastAPI + SQLAlchemy backend (`apps/api`), a hardware-capped background worker (`apps/worker`), pure TypeScript contracts & headless SDK (`packages/*`), and modular Python production engines (`engines/*`).

### Primary Applications & Clean-Room Packages

| Path | Role | Technology | Distribution Posture |
| :--- | :--- | :--- | :--- |
| `apps/studio/` | Primary Clean-Room Unified Studio (9 tabs, `Ctrl+K` Command Palette) | React 18, TypeScript, Vite 6 | Transferable Proprietary IP |
| `apps/api/` | Multi-Tenant REST API (`Auth`, `RBAC`, `Brands`, `Scenes`, `Workflows`, `Batch`, `Audio`, `Media`, `Reviews`) | FastAPI, SQLAlchemy Async, Alembic (`0001..0003`, `39` tables) | Transferable Proprietary IP |
| `apps/worker/` | Subprocess job worker (`concurrency=1` default for 8 GB hosts) | Python asyncio + FFmpeg CLI | Transferable Proprietary IP |
| `packages/shared-contracts/` | Aspect presets, safe zones, white-label configuration | TypeScript | Transferable Proprietary IP |
| `packages/scene-engine/` | `SceneGraph v1.0` contracts, validator, gradients, masks, multi-page | TypeScript | Transferable Proprietary IP |
| `packages/brand-engine/` | `BrandDNA v1.0` rules & WCAG 2.1 contrast helpers | TypeScript | Transferable Proprietary IP |
| `packages/sdk/` | Headless TypeScript client (`CreatorEngineClient`) | TypeScript | Transferable Proprietary IP |
| `engines/` | `reflow`, `quality`, `rendering`, `campaign` (`workflow_engine`, `batch_engine`), `intelligence`, `clipping`, `audio_analysis`, `scene_analysis` | Python (`OpenCV`, `NumPy`, `PyAV`, `scenedetect`, `faster-whisper`) | Transferable Clean-Room Code + Audited OSS |
| `apps/website/` | Marketing & Private Demo Site (`Request a Private Demo`, `:3000`) | React 18, Vite 6 | Included (`INCLUDE`) |
| `apps/dashboard/` | **ARCHIVED** Legacy Phase 01 Creator Workbench (`:3001`) | React 18, Vite 6 | **Archived Source-Only (Not Buyer-Facing)** |
| `apps/brand-studio/` | **EXCLUDED** Hatch-origin module (`app.db` / `@hatch/space-sdk`) | Express, Drizzle, SQLite | **Excluded from Deal & IP Transfer** |

> **Deal Perimeter Notice:** UniEraX and every other UniEraX product are **never** included in the Creator Engine exclusive buyout deal. See [`docs/sale/PRODUCT_PERIMETER.md`](docs/sale/PRODUCT_PERIMETER.md), [`docs/sale/INCLUDED_EXCLUDED_MANIFEST.md`](docs/sale/INCLUDED_EXCLUDED_MANIFEST.md), and [`docs/sale/KNOWN_LIMITATIONS.md`](docs/sale/KNOWN_LIMITATIONS.md).

---

## Quick Start (Isolated Localhost Mode)

1. Configure environment variables cleanly (see `.env.example` and [`INSTALLATION.md`](INSTALLATION.md)).
2. Migrate an isolated SQLite database:
   ```powershell
   python -m alembic -c database/alembic/alembic.ini upgrade head
   ```
3. Launch the backend API and Unified Studio (`http://127.0.0.1:8000` & `http://127.0.0.1:3002`):
   - Windows: `powershell -ExecutionPolicy Bypass -File scripts/start-local.ps1`
   - Linux/macOS: `bash scripts/start-local.sh`
4. Generate the isolated buyer showcase dataset (`PKR 0`, touches zero existing databases):
   ```powershell
   python scripts/create_acquisition_demo.py --out-dir ./tmp_demo_package
   ```

---

## Verification & Documentation Index

- [`INSTALLATION.md`](INSTALLATION.md) — Clean-clone dependency, Python/Node, FFmpeg, and database setup
- [`DEPLOYMENT.md`](DEPLOYMENT.md) — Production environment, PostgreSQL, LGPL FFmpeg policy, and hardening guide
- [`TROUBLESHOOTING.md`](TROUBLESHOOTING.md) — Common runtime, CORS, codec, and memory diagnostics
- [`CHANGELOG.md`](CHANGELOG.md) — Chronological engineering progression through `v1.0.0-RC.1`
- [`docs/DAY_07_ENGINEERING_REPORT.md`](docs/DAY_07_ENGINEERING_REPORT.md) — Complete Day 7 RC engineering & gate evidence
- [`acquisition/README.md`](acquisition/README.md) — Structured Buyer Acquisition Data Room (`01..11`)
