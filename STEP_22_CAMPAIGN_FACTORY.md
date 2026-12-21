# STEP 22 — Campaign Factory Optional Cross-Studio Orchestration

**Date:** 2026-12-21  
**Branch:** `dev/acquisition-mvp`  
**Status:** `REVIEW REQUIRED`

## 1. Summary of Changes

1. **Campaign ZIP Manifest Provenance & License Notices (`apps/api/app/api/v1/endpoints/campaigns.py`):**
   - Enriched `export_campaign_package_zip` (`POST /api/v1/campaigns/{campaign_id}/export-zip`) so `manifest.json` includes `generationMode: "deterministic"`, `provenance` (`brandVersionId`, `projectId`, `channels`, `audience`), and `licenseNotices`.
   - Fixed `NOT NULL constraint failed: exports.project_id` in `export_campaign_package_zip` when a campaign is created without an explicit `project_id` by resolving `resolve_workspace_project_id(camp.workspace_id, camp.project_id, user.user_id, db)`.

2. **Campaign Factory Studio UI (`apps/studio/src/components/ProductionPanels.tsx`):**
   - Added **Audience**, **Call to Action**, **Base Template** (`tpl_product_launch`, `tpl_editorial_quote`, `tpl_social_promo`), and **Include generated project audio/video media in ZIP** controls to `CampaignFactoryPanel`.
   - Added **Missing BrandDNA Warning** banner when `brandVersionId` is unbound, plus an explicit deterministic provenance notice (`"Provenance: Deterministic template & BrandDNA engine (no unconfigured cloud AI claimed)."`).
   - Added inline **Deliverable Inspector** (`Inspect` / `Hide Inspector`) on each Campaign Wall deliverable card displaying `status`, `safe_zone_preset`, `caption`, `cta`, and `scene_id`, alongside the direct `Edit Scene` route (`onOpenScene`).
   - Wired **11-Stage Orchestration Runs** (`listWorkflows`, `executeWorkflow`, `retryWorkflow`) directly into `CampaignFactoryPanel`, including `Run 11-Stage Orchestration Pipeline`, `Retry Failed Stage` (when `status === "failed"`), and `Open Output Scene`.

3. **Verification Test Suite (`tests/test_step22_campaign_factory.py`):**
   - Verified the **Aether Robotics Series X Launch** brief end-to-end without cloud AI dependencies:
     - Multi-format generation (`instagram_feed`, `linkedin`, `tiktok`) with QG scores and copy documents.
     - Independent scene edit (`GET /api/v1/scenes/{scene_id}` -> `PUT /api/v1/scenes/{scene_id}`) incrementing `current_version_no` from `1` to `2`.
     - Verified ZIP download containing `manifest.json` (`generationMode == "deterministic"`, `licenseNotices`, `provenance`, 3 deliverables) and valid `design.png`, `design.svg`, `design.pdf`, and `copy.md` per channel prefix.
     - Simulated 11-stage workflow failure (`simulate_failure_step="quality_gate"`) and safe `POST /api/v1/workflows/{id}/retry` completing all 7 DAG stages without creating duplicate `WorkflowRun` records.

## 2. Verification Results

| Check | Command | Result |
|---|---|---|
| Step 22 + Day 6 Pytest Suite | `python -m pytest tests/test_step22_campaign_factory.py tests/test_day6_engines_and_workflows.py -v --tb=short` | **7 passed in 59.32s** |
| Studio TypeScript Check | `npm run typecheck:studio` | **0 errors** |
| TS Contract Verification | `node tests/test_ts_contracts.mjs` | **Passed** |
| Studio Production Build | `npm run build:studio` | **Built in 28.50s** |
| Live Playwright Edge QA | Isolated API (`8202`) + UI (`3202`), `msedge` headless | **Passed** (`CONSOLE_ERRORS: 0`, `PAGE_ERRORS: 0`, `BAD_RESPONSES: 0`) |

## 3. Evidence Artifacts

- [audit_evidence/step-22/step22-campaign-factory.png](audit_evidence/step-22/step22-campaign-factory.png)
- [audit_evidence/step-22/README.md](audit_evidence/step-22/README.md)
- [tests/test_step22_campaign_factory.py](tests/test_step22_campaign_factory.py)
