# STEP 03 — Contracts, Modular Boundaries, Durable Job & Data Lifecycle Report

**Step:** 03 — Contracts, modular boundaries, durable job and data lifecycle  
**Status:** `REVIEW REQUIRED` (awaiting founder `APPROVE STEP 04`)  
**Previous Approval:** Founder `APPROVE STEP 03` (2026-12-21)  
**Branch:** `dev/acquisition-mvp` (based on `4e9c4bf`)  
**Expenditure:** PKR 0  

---

## 1. What Changed & Why

1. **Versioned Module Manifest & Asset Handoff Contracts:**
   - Added `MODULE_MANIFEST_VERSION = "1.0.0"`, `CREATOR_MODULE_MANIFEST` (17 entries: `overview` launcher + `1. Design Studio` through `16. Providers & Vault`), and `AssetHandoffPayload` / `DocumentLifecycleState` to [`engines/shared_contracts/__init__.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/engines/shared_contracts/__init__.py) and [`packages/shared-contracts/src/index.ts`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/shared-contracts/src/index.ts).
   - Exposed `GET /api/v1/modules/manifest` in [`apps/api/app/api/v1/endpoints/health.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/api/v1/endpoints/health.py) and `client.getModuleManifest()` in [`packages/sdk/src/index.ts`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/sdk/src/index.ts).
2. **Storage Checksums & Durable Job Retry/Recovery:**
   - Added `compute_file_sha256()` (64 KiB streaming read) to [`apps/api/app/core/storage_security.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/core/storage_security.py).
   - Added `POST /api/v1/jobs/{job_id}/retry` (idempotent when active, records `JobAttempt` audit row, enforces `editor`+ RBAC and 5-attempt limit) and `POST /api/v1/jobs/recover-stale` in [`apps/api/app/api/v1/endpoints/media_and_jobs.py`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/api/v1/endpoints/media_and_jobs.py).
   - Added `listJobs()`, `getJob()`, `cancelJob()`, `retryJob()`, and `recoverStaleJobs()` to [`packages/sdk/src/index.ts`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/sdk/src/index.ts).
3. **Architecture Decision Records & Schema Registry:**
   - Added `ADR-004` & `ADR-005` in [`docs/architecture/DECISIONS.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/architecture/DECISIONS.md).
   - Created [`docs/architecture/SCHEMA_REGISTRY.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/architecture/SCHEMA_REGISTRY.md) with ER diagram and canonical table ownership (zero duplicate tables).

---

## 2. Verification Results

| Check | Result | Notes |
| :--- | :--- | :--- |
| `tests/test_step03_contracts_and_lifecycle.py` | **3 passed, 0 failed** | Manifest parity, SHA-256 + containment, cancel/reopen/retry/RBAC/recover-stale |
| `tests/test_alembic_migrations.py` | **1 passed, 0 failed** | Isolated SQLite upgrade/downgrade round-trip |
| `npm run typecheck:studio` | **0 errors** | Studio + 4 workspace packages (`shared-contracts`, `scene-engine`, `brand-engine`, `sdk`) |
| `node tests/test_ts_contracts.mjs` | **Passed** | Shared TS contracts verified |

---

## 3. Protected Data, Security & Cost Summary

- **Expenditure:** PKR 0.
- **Protected DB SHA-256 Checksums:** Unchanged (`storage/unierax.db`: `425747F6...2ED25F26`, `apps/brand-studio/app.db`: `99FA2D45...8EB92B5D`).
- **Remaining Deferred Items:** Video Studio SQLite timeline persistence (Step 15) and Animation Studio decoupling from SceneDocument (Step 18) remain tracked in `CREATOR_MODULE_MANIFEST` (`animation.independent = false` until Step 18).
