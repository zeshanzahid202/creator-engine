# STEP 17 — Audio Studio & Voice Workflow

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 18`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`apps/api/app/api/v1/endpoints/audio.py`**:
  - Fixed `MediaAsset` persistence in `mix_wav_endpoint` and `synthesize_local_tts_endpoint` by removing invalid `media_type` / `source_type` kwargs and setting `uploaded_by_id=user.user_id` and `status="ready"`.
- **`apps/studio/src/components/ProductionPanels.tsx` (`AudioStudioPanel`)**:
  - Added Undo/Redo (`audioUndo`, `audioRedo`) and persisted Audio Studio session state (`ce_audio_session_${workspaceId}`) wired into `WorkspaceHeaderBar`.
  - Expanded DSP presets to 6 validated presets (`Broadcast Voice`, `Podcast Warmth`, `Social Punch`, `Ambient Bed`, `De-Mud Vocal`, `Crisp Narration`) and wired `trim_start` / `trim_end` to `/api/v1/audio/process-wav`.
  - Added `2-Track Audio Mix (Primary + Bed)` UI (`bgAssetId`, `primaryVol`, `bgVol`, `Mix 2 Tracks to WAV` calling `/api/v1/audio/mix-wav`).
  - Added `Local Offline Voiceover (SAPI5)` UI (`listLocalTtsVoices`, voice selector, script box, `Synthesize Local Voiceover WAV` calling `/api/v1/audio/tts-local`) with honest availability badge.
- **`tests/test_step17_audio_studio.py`**:
  - Tested 2 WAV uploads, 96-bin PCM waveform + `peak_dbfs` extraction, region trim (`0.5s`–`2.5s`) + DSP processing verified with `wave.open`, 2-track WAV mixing (`RIFF` output), local SAPI5 TTS listing & synthesis, and honest unconfigured ElevenLabs rejection (`400`/`401`/`402`/`403`/`422`/`503`).

## 2. Verification Results
- **Pytest (`tests/test_step17_audio_studio.py`):** `1 passed in 22.48s` (`0` failed, `0` skipped).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded in `33.33s`.
- **Live Playwright Edge QA (`5. Audio Studio` on isolated `8197` / `3197`):** Verified 96-bin PCM waveform extraction, 2-track WAV mix, playable `<audio>` element, `0` console errors, `0` page errors, and `0` HTTP 5xx responses. Screenshot saved at `audit_evidence/step-17/step17-audio-studio.png`.
- **Database Checksums:** Unchanged since Step 16 (`apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`, `storage/unierax.db`: `B1B6EC5E69093E26C09DAA2F76D34D9750D74DF8393D43269201E0400088F069`).
