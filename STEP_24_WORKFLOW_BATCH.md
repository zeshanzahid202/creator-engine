# STEP 24 — Visual Workflow Automation & Professional Batch Jobs

**Date:** 2026-12-21  
**Branch:** `dev/acquisition-mvp`  
**Status:** `REVIEW REQUIRED`

## 1. Summary of Changes

1. **Workflow DAG Validation & Recipes ([workflows.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/api/v1/endpoints/workflows.py)):**
   - Added `GET /api/v1/workflows/recipes` returning 3 reusable deterministic workflow recipes (`recipe_aether_launch`, `recipe_social_reflow`, `recipe_editorial_pack`).
   - Added `POST /api/v1/workflows/validate-dag` enforcing typed node/port transition rules (`inputs`, `brand`, `copy`, `scene`, `transform`, `quality`, `approval`, `export`), rejecting self-loops, invalid port connections, and cycles via Kahn's topological sort.

2. **Batch CSV Preview, Escaping, Deduplication & Cancellation ([batch.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/api/v1/endpoints/batch.py)):**
   - Added `POST /api/v1/batch/preview-csv` parsing CSV rows, escaping template variables via `html.escape`, validating required `headline` fields, deduplicating repeated slugs (`dup-row` -> `dup-row_2`), resolving naming patterns, and reporting `concurrency_limit: 2` and `memory_budget_mb: 512`.
   - Added `POST /api/v1/batch/{batch_id}/cancel` to cancel active/pending batch jobs cleanly.

3. **Visual `WorkflowCanvas` & Batch Studio UI ([WorkflowAndBatchPanel.tsx](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/studio/src/components/WorkflowAndBatchPanel.tsx), [index.ts](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/sdk/src/index.ts)):**
   - Added `listWorkflowRecipes`, `validateWorkflowDag`, `previewBatchCsv`, and `cancelBatchJob` to `CreatorEngineClient`.
   - Built an interactive `WorkflowCanvas` with typed nodes/ports, zoom controls, node addition/connection with live cycle & port rejection, node inspector & coordinate nudge, workspace `Save DAG` / `Reopen Saved` (visual coordinates persisted separately from backend execution), reusable recipe selector, and **Copilot Propose DAG** with an explicit confirmation gate.
   - Added `Output Naming Pattern`, `Preview & Validate CSV`, and `Cancel` batch controls to `BatchAutomationPanel`.

4. **Verification Suite ([test_step24_workflows_batch.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/tests/test_step24_workflows_batch.py)):**
   - Verified valid DAG topological sort, cycle rejection, invalid port rejection, workflow execute/fail/retry/cancel, 10-row CSV preview/escaping/deduplication, 10-row batch render into 10 distinct PNGs inside a verified ZIP, and batch cancellation.

## 2. Verification Results

| Check | Command | Result |
|---|---|---|
| Step 24 + Day 6 Pytest Suite | `python -m pytest tests/test_step24_workflows_batch.py tests/test_day6_engines_and_workflows.py -v --tb=short` | **7 passed in 82.88s** |
| Studio TypeScript Check | `npm run typecheck:studio` | **0 errors** |
| TS Contract Verification | `node tests/test_ts_contracts.mjs` | **Passed** |
| Studio Production Build | `npm run build:studio` | **Built in 46.41s** |
| Live Playwright Edge QA | Isolated API (`8204`) + UI (`3204`), `msedge` headless | **Passed** (`CONSOLE_ERRORS: 0`, `PAGE_ERRORS: 0`, `BAD_RESPONSES: 0`) |

## 3. Evidence Artifacts

- [audit_evidence/step-24/step24-workflow-canvas.png](audit_evidence/step-24/step24-workflow-canvas.png)
- [audit_evidence/step-24/README.md](audit_evidence/step-24/README.md)
- [tests/test_step24_workflows_batch.py](tests/test_step24_workflows_batch.py)
