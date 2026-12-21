# STEP 28 — Hardening, Performance, Accessibility, Licenses & Clean-Room Release Gate

**Date:** 2026-12-21  
**Branch:** `dev/acquisition-mvp`  
**Status:** `REVIEW REQUIRED`

## 1. Performance Measurements (Same Hardware)
- **API Import Breakdown (warm/cached):** `database: 3.88s | worker_service: 0.72s | api_router: 3.10s` (**7.70s** total, meeting `<= 8s` target; initial cold uncached OneDrive/Defender import measured at `26.465s`).
- **Studio Production Bundle (`apps/studio/dist/assets`):**
  - Initial route JS (`index-BydoNX8q.js`): **42.95 KB gzip** (`143.81 KB` raw) — well under the `<= 250 KB gzip` target.
  - Lazy/split vendor chunks: `iconify-lucide-data` (`107.87 KB gzip`), `konva-vendor` (`59.50 KB gzip`), `react-vendor` (`44.94 KB gzip`), `lottie-vendor` (`33.47 KB gzip`).

## 2. Security, SBOM & Clean-Room Redistribution Gate
- **Security & Isolation (`tests/test_step28_hardening_gate.py`):**
  - Verified path traversal / `..` escape rejection (`resolve_safe_storage_path`), secret redaction (`redact_secrets`), unauthenticated rejection (`401`), cross-workspace IDOR rejection (`403`), and `_quarantine/` exclusion from `apps/studio/dist` and `packages/python-sdk`.
- **SBOM & License Gate ([LICENSE_AND_REDISTRIBUTION_GATE.md](docs/LICENSE_AND_REDISTRIBUTION_GATE.md), [python_packages.json](docs/sbom/python_packages.json)):**
  - Enumerated **81** Python packages in `docs/sbom/python_packages.json`.
  - **External Legal/Redistribution Blocker Documented:** Local `ffmpeg -version` is built with `--enable-gpl --enable-version3 --enable-libx264 --enable-libx265 --enable-libxvid` (GPLv3). Commercial desktop distribution requires switching to an LGPL FFmpeg build (`--disable-gpl`) or external user-supplied binary, plus IP counsel review of transitive wheels (`av`, `ctranslate2`, `faster-whisper`, `reportlab`, etc.) and IP assignment.

## 3. Accessibility Smoke Verification
- Verified keyboard `Tab` focus movement across interactive controls and Light Theme switching via Playwright (`msedge` headless, `1280x800`) with `CONSOLE_ERRORS: 0`, `PAGE_ERRORS: 0`.

## 4. Verification Results

| Check | Command | Result |
|---|---|---|
| Step 28 Security & Gate Suite | `python -m pytest tests/test_step28_hardening_gate.py -v --tb=short` | **1 passed in 8.14s** |
| Playwright A11y & Theme Smoke | Isolated API (`8208`) + UI (`3208`), `msedge` headless | **Passed** (`CONSOLE_ERRORS: 0`, `PAGE_ERRORS: 0`) |
| FFmpeg License Audit | `ffmpeg -version` | **GPLv3 blocker documented** |
| Python SBOM | `pip list --format=json` | **81 packages recorded** |

## 5. Evidence Artifacts
- [docs/LICENSE_AND_REDISTRIBUTION_GATE.md](docs/LICENSE_AND_REDISTRIBUTION_GATE.md)
- [docs/sbom/python_packages.json](docs/sbom/python_packages.json)
- [audit_evidence/step-28/step28-a11y-light-theme.png](audit_evidence/step-28/step28-a11y-light-theme.png)
- [tests/test_step28_hardening_gate.py](tests/test_step28_hardening_gate.py)
