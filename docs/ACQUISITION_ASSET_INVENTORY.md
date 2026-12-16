# Creator Engine — Acquisition Asset Inventory (`docs/ACQUISITION_ASSET_INVENTORY.md`)

**Transaction Scope:** Complete, exclusive transfer of **Creator Engine (`v1.0.0-RC.1` Clean-Room Edition)** ONLY.  
**Transferability Audit Date:** `2026-12-16` (`0` shared source dependencies with unrelated UniEraX products verified).

---

## 1. Schedule A — Included Assets (`148` Clean-Room Core Files = `24,740 LOC` + Packaging & Docs)

| Asset Category | Exact Repository Paths Included | Ownership / License Basis |
| :--- | :--- | :--- |
| **1. Clean-Room Studio Frontend** | `apps/studio/` (`App.tsx`, `DesignCanvasStudio.tsx`, `ProductionPanels.tsx`, `WorkflowAndBatchPanel.tsx`, white-label config) | Original UniEraX code *(pending `CB-05` Deed)* + MIT/ISC npm deps |
| **2. Shared TypeScript SDK & Packages** | `packages/shared-contracts/`, `packages/scene-engine/`, `packages/brand-engine/`, `packages/sdk/` | Original clean-room TS IP (`DEFAULT_WHITE_LABEL_CONFIG` supports instant rebrand) |
| **3. Backend API & Background Worker** | `apps/api/` (`80` paths / `92` HTTP ops, Argon2id auth, 5-role RBAC, traversal-safe storage, fixed `requirements.txt`), `apps/worker/` | Original UniEraX Python IP *(pending `CB-05`)* |
| **4. Proprietary Core Engines** | `engines/reflow/`, `engines/quality/`, `engines/campaign/`, `engines/intelligence/`, `engines/rendering/`, plus audio/media/clipping/enhancement/reframing modules (`15` dirs) | Original Python engines *(FFmpeg subprocess decoupled + permissive PyPI libs)* |
| **5. Database Migrations & Schemas** | `database/alembic/` (`versions/0001..0003`, `38` ORM tables / `39` SQLite runtime tables), `database/migrations/` | Original schema IP (zero customer PII; clean DDL) |
| **6. Verification, Benchmarks & Build Tooling** | `tests/` (`48 passed, 1 skipped` pytest, `test_ts_contracts.mjs`, benchmarks), `scripts/` (`test-runner.js`, `build_release_rc.py`, `create_acquisition_demo.py`, `start-local.*`) | Original QA & automation suite |
| **7. Technical, Compliance & Demo Docs** | `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md`, `docs/*` (Buyer-facing architecture/security/API/DB/benchmarks), `SBOM_*.cdx.json`, `THIRD_PARTY_NOTICES.md`, `acquisition/01–11`, `20–26` (sanitized) | Full buyer technical & sales-enablement kit |
| **8. Optional Legacy Frontend *(Buyer Election)*** | `apps/dashboard/`, `apps/website/`, `packages/shared/`, `packages/ui/` (`58` files, `9,469` LOC) | Optional legacy UI archive; note `apps/dashboard` contains deprecated static mock views disabled in `apps/studio` |

---

## 2. Schedule B — Strictly Excluded Assets (`UniEraX Firewall`)

The following items remain **100% excluded** from sale, evaluation archives, and non-compete restrictions:
1. **UniEraX Parent Entity, Trademarks & Domain Names:** All brand ownership of **UniEraX** (`DEFAULT_WHITE_LABEL_CONFIG` separates Creator Engine visual branding cleanly within `14–30` days post-close).
2. **All Other UniEraX Commercial Products & R&D:** **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, remaining six planned products, and internal company agents/research (`0` code imports exist between Creator Engine and these products).
3. **Quarantined Legacy Sandbox (`apps/brand-studio/`):** `21` files (`5,626` LOC) + `@hatch/space-sdk` + `346` isolated Node packages (`CB-04`).
4. **Private Local Databases & Backups:** `storage/unierax.db`, `storage/temporary/audit_isolated_test.db`, `apps/brand-studio/app.db*`, `_backups/`, `.env*`, personal dev logs/keys.
5. **External Copyleft Binaries:** Host developer `ffmpeg.exe` / `ffprobe.exe` (`BtbN.FFmpeg.GPL`, `GPL-3.0-or-later`, `CB-01`).
6. **Internal Confidential M&A Strategy Files:** Founder pricing floors, negotiation scripts, and CRM/outreach logs (`acquisition/14–19`, `27–48`, `52–58` internal folders).
