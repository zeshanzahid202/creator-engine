# Creator Engine — Zero-Cost Reproducible Screen Recording Guide

**Objective:** Record Versions B (`4–6 min`) and C (`10–15 min`) live interactive walkthroughs at **PKR 0** using free local tooling (`Windows Game Bar` / `OBS Studio` / `FFmpeg` + isolated sandbox `run-sandbox-demo.ps1`) with zero secret exposure.

---

## 1. Pre-Recording Sanitization Checklist
1. Launch **exclusively** via the isolated sandbox (`powershell -ExecutionPolicy Bypass -File acquisition/25-demo-sandbox/run-sandbox-demo.ps1 -Reset`) using synthetic account `demo-buyer@example.com` / `DemoBuyer!2026`.
2. Close personal browser tabs, notifications, Slack/email clients, and hide desktop icons/Windows taskbar paths showing personal usernames.
3. Verify `.env` files are NEVER opened on screen; use `127.0.0.1:3015` at `1920x1080` or `1440x900` (`100%` browser zoom).
4. Set mic input cleanly (or record silent clicks + clean SRT/bottom captions inside OBS/FFmpeg if recording without quiet studio audio).

---

## 2. Recording Workflow (`PKR 0` Free Tooling)
1. **Option 1 (Windows Native):** Open `http://127.0.0.1:3015` in full browser window -> press `Win + Alt + R` to record window cleanly to MP4.
2. **Option 2 (OBS Studio Free / Open-Source):** Create a `Window Capture` scene matching exact browser viewport (`1920x1080`, `30 fps`), recording `.mkv` -> remux `.mp4` / `.webm`.
3. **Option 3 (Automated Clean Screenshot Reel — Already Verified):**
   `acquisition/24-demo-videos/CREATOR_ENGINE_EXECUTIVE_OVERVIEW.webm` is generated programmatically from verified sandbox screenshots + title cards via `ffmpeg.exe` (`libvpx-vp9`, royalty-free WebM).

---

## 3. Post-Capture Inspection Before Buyer Sharing
- Scrub full video timeline frame-by-frame to confirm zero local paths (`C:\Users\...`), zero private emails, and zero `OPENAI_API_KEY` / token strings appear in browser DevTools or terminal panes.
- Store final buyer-cleared recordings inside `acquisition/24-demo-videos/` alongside SHA-256 verification and classify as **Stage 1–2 Buyer Safe**.
