# STEP 15 — Video Studio Persistent Professional Multi-Track Timeline

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 16`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`apps/studio/src/components/ProductionPanels.tsx` (`VideoStudioPanel`)**:
  - Added timeline `Undo` / `Redo` (`timelineUndo`, `timelineRedo`), timeline `Zoom` (`timelineZoom`), and `Save Timeline` persistence (`ce_video_timeline_${workspaceId}`) wired into `WorkspaceHeaderBar`.
  - Added `Lock V1` track protection, interactive `Playhead` scrubber, `Duplicate` clip action alongside `Split` and `Remove`, `A1 AUDIO` (`Mute A1` + `Gain` slider), `T1 Captions (SRT)` editor, `Transition Duration` (`transitionSec`), and `Color / LUT Preset` (`colorPreset`) passed to `/api/v1/media/compose-timeline`.
- **`tests/test_step15_video_timeline.py`**:
  - Generates 3 real mixed-media WebM clips (FFmpeg `testsrc2` + `sine`) and a WAV audio track, uploads all 4 assets, persists & reloads a `video_composition` `SceneDocument` (`canvas.durationMs > 0`), composes a 3-clip trimmed + crossfaded + audio-muxed + SRT-captioned + LUT-graded `16:9` WebM timeline, and probes the exported file with `ffprobe` to verify `1280x720` video, audio stream presence, and `>3.0s` synchronized duration.

## 2. Verification Results
- **Pytest (`tests/test_step15_video_timeline.py`):** `1 passed in 11.70s` (`0` failed, `0` skipped).
- **Regression Suites (`tests/test_engine_rendering.py`, `tests/test_rc2_studios_and_infra.py`):** `5 passed` (run immediately prior).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded in `12.28s`.
- **Live Playwright Edge QA:** Verified `3. Video Studio` with uploaded WebM clip, `V1 SEQUENCE (3 clip(s))`, `A1 AUDIO`, `Save Timeline`, rendered playable `<video>` WebM output, `0` console errors, `0` page errors, and `0` HTTP 5xx responses. Screenshot saved at `audit_evidence/step-15/step15-video-timeline.png`.
- **Protected Databases:** `storage/unierax.db` (`425747F6DA5380AC1A3A943E6EEAA9D3C37A30D755A86D4C4C3196492ED25F26`) and `apps/brand-studio/app.db` (`99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`) verified unmodified.
