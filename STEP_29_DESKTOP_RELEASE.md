# STEP 29 — Production Desktop Installer, Offline-First Runtime & Release Candidates

**Date:** 2026-12-21  
**Branch:** `dev/acquisition-mvp`  
**Status:** `REVIEW REQUIRED`

## 1. Summary of Changes & Build Artifacts

1. **Managed Sidecar Cold-Start Hardening ([main.cjs](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/desktop/src/main.cjs)):**
   - Increased `waitForHealth` timeout from `25000 ms` to `60000 ms` after packaged executable smoke testing caught a cold-import timeout on OneDrive/Windows Defender hardware.
   - Verified `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true`, `requestSingleInstanceLock()`, isolated `CREATOR_DESKTOP_USER_DATA` SQLite DB (`creator_desktop.db`), and clean `before-quit` / `will-quit` sidecar shutdown.

2. **Internal Windows Release Candidate (`npm --prefix apps/desktop run dist:win`):**
   - **NSIS Installer:** `dist_rc/desktop-win/Creator Engine-v1.1.0-RC.3-win-x64.exe`
     - Size: `103,805,968` bytes
     - SHA-256: `c115b4064fbe26fe57a496fc3c3e5529e0d6271ff383c0f4610edeb5a06ab531`
   - **Unpacked Executable:** `dist_rc/desktop-win/win-unpacked/Creator Engine.exe`
     - Size: `213,947,904` bytes
     - SHA-256: `176af95b1247d3b7af842cec274f22e71f6f52eb376c27727a84cfdef441892c`

3. **Disclosures & Prerequisites (Honest Self-Contained Disclosure):**
   - **Unsigned Binary:** `no code signing certificate configured, signing is skipped` — Windows SmartScreen warning will appear until signed with an EV/OV code-signing certificate.
   - **System Prerequisites:** The Electron package bundles `studio-dist` and the Python backend source (`backend/apps/api`, `backend/apps/worker`, `backend/engines`, `backend/database`), and relies on host Python 3.11+ and LGPL/system FFmpeg on `PATH` (full Python/FFmpeg runtime embedding deferred pending Step 28 GPLv3 FFmpeg replacement).
   - **Clean-Room Check:** Verified `_quarantine/` is absent from `dist_rc/desktop-win/win-unpacked/resources/`.

## 2. Verification Results

| Check | Command | Result |
|---|---|---|
| NSIS Installer Build | `npm --prefix apps/desktop run dist:win` | **Built cleanly** (`electron-builder 26.18.0`) |
| Packaged EXE Launch (Run 1) | `Creator Engine.exe` (`CREATOR_DESKTOP_SMOKE_EXIT=1`) | **Exit 0** + `creator_desktop.db` created |
| Packaged EXE Restart (Run 2) | `Creator Engine.exe` (same `userData`) | **Exit 0** |
| Quarantine Exclusion | Check `win-unpacked/resources/` | **`_quarantine` absent** |
