# STEP 19 — AI Media Generation Studio with Persistent Provider Jobs

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 20`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`apps/studio/src/components/ClippingAndVideoGenPanel.tsx` (`AIVideoStudioPanel`)**:
  - Added `Mode` (`text_to_video` / `image_to_video`), `Aspect Ratio` (`16:9` / `9:16` / `1:1`), and `Duration` (`2`–`15s`) controls wired to `client.submitVideoGenJob`.
  - Added explicit paid-provider billing authorization checkbox (`paidConsent`) when a `cloud_api` provider is selected.
  - Added `Provider Job Queue` (`listVideoGenJobs` + `Refresh` + `Cancel` calling `cancelVideoGenJob`).
- **`tests/test_step19_ai_video_gen.py`**:
  - Verified `GET /api/v1/video-gen/providers/status` reports honest provider availability (`comfyui_local`, `gemini_veo`, `runway_api`, `luma_dream_machine`).
  - Verified `POST /api/v1/video-gen/jobs` fails closed (`503`) when no provider is configured/reachable.
  - Tested mocked provider lifecycle (`submit` -> `list` -> `cancel` -> `status == "cancelled"`).

## 2. Verification Results
- **Pytest (`tests/test_step19_ai_video_gen.py`):** `1 passed in 50.65s` (`0` failed, `0` skipped).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded in `26.75s`.
- **Live Playwright Edge QA (`4. AI Video Studio` on isolated `8199` / `3199`):** Verified provider inventory, `Provider Job Queue (0)`, fail-closed `503` toast on unconfigured dispatch, and `0` page errors. Screenshot saved at `audit_evidence/step-19/step19-ai-video-studio.png`.
- **External Blockers:** Live cloud/local generation remains externally blocked until ComfyUI (`COMFYUI_BASE_URL`) or a commercial API key (`GEMINI_API_KEY`, `RUNWAY_API_SECRET`, `LUMA_API_KEY`) is configured by the operator.
- **Database Checksums:** Unchanged since Step 16 (`apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`, `storage/unierax.db`: `B1B6EC5E69093E26C09DAA2F76D34D9750D74DF8393D43269201E0400088F069`).
