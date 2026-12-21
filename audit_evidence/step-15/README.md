# Step 15 Evidence — Video Studio Persistent Professional Multi-Track Timeline

- **Date:** 2026-12-21
- **Branch:** `dev/acquisition-mvp`
- **Artifacts:**
  - `step15-video-timeline.png`: Live `3. Video Studio` showing `V1 SEQUENCE (3 clip(s) · 4.5s)`, Playhead scrubber, `Lock V1`, `Save Timeline`, `Split` & `Duplicate` clip controls, `A1 AUDIO` Mute/Gain, `T1 Captions (SRT)`, `Transition Duration`, `Color / LUT Preset`, and playable rendered VP9 WebM `<video>` in the Program Monitor.
- **Verification Summary:**
  - `python -m pytest tests/test_step15_video_timeline.py -v --tb=short`: **1 passed in 11.70s** (3 real mixed-media clips + WAV audio mux + SRT captions + crossfade + `ffprobe` sync/dimensions verification)
  - `npm run typecheck:studio`: **0 errors**
  - `node tests/test_ts_contracts.mjs`: **Passed**
  - `npm run build:studio`: **Built in 12.28s**
  - Live Playwright Edge QA: `has_video: true`, `has_v1_3clips: true`, `has_a1: true`, `console_errors: []`, `page_errors: []`, `server_5xx: []`
  - Protected DB SHA-256 unchanged:
    - `storage/unierax.db`: `425747F6DA5380AC1A3A943E6EEAA9D3C37A30D755A86D4C4C3196492ED25F26`
    - `apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`
