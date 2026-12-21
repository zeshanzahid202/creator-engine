# STEP 21 — BrandDNA, QualityGate, Creative Genome & Adaptive Layout

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 22`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`apps/api/app/api/v1/endpoints/genome.py`**:
  - Fixed `AttributeError: 'BrandKit' object has no attribute 'description'` in `_load_and_build_genome` using `getattr(k, "description", "")`.
- **`packages/sdk/src/index.ts`**:
  - Added `getWorkspaceGenome(workspaceId)` (`/intelligence/genome?workspace_id=...`) and `synthesizeWorkspaceGenome(workspaceId)` (`/intelligence/genome/synthesize`).
- **`apps/studio/src/components/ProductionPanels.tsx` (`BrandDnaStudioPanel`)**:
  - Added `Export JSON` and `Import JSON` for BrandDNA kits.
  - Added `Workspace Creative Genome` card with `Synthesize Genome` action displaying workspace-local recommendations and provenance.
- **`tests/test_step21_brand_quality_genome.py`**:
  - Verified WCAG contrast math (`contrast_ratio`), 2 independent brands, violation vs clean content validation, QualityGate auto-fix (`after.score >= before.score` and `>= 70`), 4-aspect reflow + export (`1:1`, `4:5`, `9:16`, `16:9`), Creative Genome synthesis, and cross-workspace isolation (`403` / `404` on cross-tenant access).

## 2. Verification Results
- **Pytest (`tests/test_step21_brand_quality_genome.py`, `tests/test_brand_dna_v1.py`):** `6 passed in 53.19s` (`0` failed, `0` skipped).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded.
- **Live Playwright Edge QA (`8. BrandDNA Studio` on isolated `8201` / `3201`):** Verified brand creation, restricted-word violation check, `Synthesize Genome`, `0` console errors, `0` page errors, and `0` HTTP 5xx responses. Screenshot saved at `audit_evidence/step-21/step21-brand-genome.png`.
- **Database Checksums:** Unchanged since Step 16 (`apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`, `storage/unierax.db`: `B1B6EC5E69093E26C09DAA2F76D34D9750D74DF8393D43269201E0400088F069`).
