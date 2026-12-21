# Step 16 Evidence — Clipping, Transcript & Intelligent Reframe

- **Date:** 2026-12-21
- **Branch:** `dev/acquisition-mvp`
- **Artifacts:**
  - `step16-clipping-studio.png`: Live `11. Clipping Studio` showing `Analyze Scenes & Speech Readiness`, honest Whisper STT status badge, `Smart Reframe Mode` (`Active Crop / Reframe`), `Caption Style Preset`, `Burn Timed Captions Into Clips`, `Candidate Queue (3/3 Approved)`, `Timed Transcript / SRT Sidecar Track`, and `Download clips_batch_*.zip`.
- **Verification Summary:**
  - `python -m pytest tests/test_step16_clipping.py -v --tb=short`: **1 passed in 35.30s** (real WebM scene detection, honest Whisper readiness, DB transcript edit/reopen, 3 approved `ClipCandidate`s, 9:16/1:1/16:9 batch ZIP with burned captions + `ffprobe` validation)
  - `npm run typecheck:studio`: **0 errors**
  - `node tests/test_ts_contracts.mjs`: **Passed**
  - `npm run build:studio`: **Built cleanly**
  - Live Playwright Edge QA (isolated ports `8196` / `3196`): `has_zip_download: true`, `has_candidate_queue: true`, `console_errors: []`, `page_errors: []`, `server_5xx: []`
