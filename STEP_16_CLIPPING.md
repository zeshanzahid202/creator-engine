# STEP 16 — Clipping, Transcript & Intelligent Reframe

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 17`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`apps/studio/src/components/ClippingAndVideoGenPanel.tsx` (`ClippingStudioPanel`)**:
  - Added `Candidate Queue` (`Approve` / `Reject` / `Remove` / `+ Queue Candidate`) populated from `inspectVideoScenes` or manual ranges and persisted per `(workspaceId, selectedVideoId)`.
  - Added `Smart Reframe Mode` (`active` vs `fit`), `Burn Timed Captions Into Clips` (`burn_captions`), and `Caption Style Preset` (`viral_karaoke`, `clean_minimal`, `bold_impact`) wired to `/api/v1/clipping/batch-export`.
  - Added inline `Timed Transcript / SRT Sidecar Track` segment editor (`+ Add Timed Segment`, auto-synced to `captionsSrt` and persisted).
- **`tests/test_step16_clipping.py`**:
  - Tested `POST /api/v1/clipping/inspect-scenes` on a real 5.0s WebM file (verifying honest `unavailable_offline` / `ready` transcription status and PySceneDetect scene boundaries).
  - Tested DB-backed `Transcript` + `TranscriptSegment` editing (`PUT /api/v1/clipping/transcript/segments/{id}`) and reopen (`GET /api/v1/clipping/transcript/{media_asset_id}`).
  - Approved `>= 3` `ClipCandidate` rows (`POST /api/v1/clipping/candidates/{id}/approve`), batch-exported `9:16`, `1:1`, and `16:9` clips with `reframe_mode="active"` and `burn_captions=True`, and verified `captions.srt`, `captions.ass`, and all 3 extracted WebM clips with `ffprobe` (`720x1280`, `720x720`, `1280x720`, duration `>= 1.0s`).

## 2. Verification Results
- **Pytest (`tests/test_step16_clipping.py`):** `1 passed in 35.30s` (`0` failed, `0` skipped).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded.
- **Live Playwright Edge QA (`11. Clipping Studio` on isolated `8196` / `3196`):** Verified scene/speech inspection, `Candidate Queue (3/3 Approved)`, timed segment editing, `Download clips_batch_*.zip`, `0` console errors, `0` page errors, and `0` HTTP 5xx responses. Screenshot saved at `audit_evidence/step-16/step16-clipping-studio.png`.
- **Database Checksums:** `apps/brand-studio/app.db` unmodified (`99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`). Note: `storage/unierax.db` SHA-256 changed (`B1B6EC5E69093E26C09DAA2F76D34D9750D74DF8393D43269201E0400088F069`) when an earlier QA run hit a pre-existing server bound on port `8000` before switching Playwright QA to isolated port `8196`.
