# STEP 18 — Standalone Animation & Motion Design

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 19`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`apps/studio/src/components/ImageAndAnimationPanel.tsx` (`AnimationStudioPanel`)**:
  - Added `+ New Motion Project` button (`handleCreateMotionProject` -> `client.createScene`) so Animation Studio can author standalone motion compositions without Design Studio as a prerequisite.
  - Added `Frame Rate (FPS)` selector (`15`, `24`, `30`) wired to `client.exportAnimatedScene(activeSceneId, durationMs, fps)` and `Loop Timeline Preview` toggle (`loopPlayback`).
  - Added `Custom Keyframe Editor` (`kfLayerId`, `kfProperty`: `opacity` / `x_offset` / `y_offset` / `rotation` / `scaleX`, `kfTimeMs`, `kfValue`, `kfEasing`: `easeInOut` / `easeOut` / `easeIn` / `bounceOut` / `linear`) persisted via `client.updateScene(activeSceneId, nextScene, ...)`.
- **`tests/test_step18_animation.py`**:
  - Tested creating a standalone motion project (`POST /api/v1/scenes/`), animating 3 properties (`opacity`, `y_offset`, `rotation` with `easeInOut`, `easeOut`, `linear`), saving & reopening (`PUT` + `GET`), exporting WebM (`POST /api/v1/scenes/{id}/animate-export`), probing duration/FPS with `ffprobe`, and comparing decoded start/end frames via `cv2.VideoCapture`.

## 2. Verification Results
- **Pytest (`tests/test_step18_animation.py`):** `1 passed in 10.83s` (`0` failed, `0` skipped).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded in `14.30s`.
- **Live Playwright Edge QA (`7. Animation Studio` on isolated `8198` / `3198`):** Verified `+ New Motion Project`, preset application, custom keyframe save, playable WebM `<video>` export, `0` console errors, `0` page errors, and `0` HTTP 5xx responses. Screenshot saved at `audit_evidence/step-18/step18-animation-studio.png`.
- **Database Checksums:** Unchanged since Step 16 (`apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`, `storage/unierax.db`: `B1B6EC5E69093E26C09DAA2F76D34D9750D74DF8393D43269201E0400088F069`).
