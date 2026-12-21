# Step 17 Evidence — Audio Studio & Voice Workflow

- **Date:** 2026-12-21
- **Branch:** `dev/acquisition-mvp`
- **Artifacts:**
  - `step17-audio-studio.png`: Live `5. Audio Studio` showing WaveSurfer Deck, `Backend 96-Bin PCM Envelope` (`2.5s · Peak -0.0 dBFS`), `<audio>` player for mixed 2-track WAV, 6 DSP presets (`Broadcast Voice`, `Podcast Warmth`, `Social Punch`, `Ambient Bed`, `De-Mud Vocal`, `Crisp Narration`), `2-Track Audio Mix (Primary + Bed)`, and `Local Offline Voiceover (SAPI5)`.
- **Verification Summary:**
  - `python -m pytest tests/test_step17_audio_studio.py -v --tb=short`: **1 passed in 22.48s** (2 WAV tracks, 96-bin PCM waveform + `peak_dbfs`, region trim + DSP chain, 2-track WAV mix, SAPI5 local TTS, honest ElevenLabs blocked check)
  - `npm run typecheck:studio`: **0 errors**
  - `node tests/test_ts_contracts.mjs`: **Passed**
  - `npm run build:studio`: **Built in 33.33s**
  - Live Playwright Edge QA (isolated ports `8197` / `3197`): `has_waveform: true`, `has_audio_el: true`, `console_errors: []`, `page_errors: []`, `server_5xx: []`
