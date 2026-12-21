# Creator Engine — License, SBOM & Clean-Room Redistribution Gate

**Date:** 2026-12-21  
**Branch:** `dev/acquisition-mvp`  
**Status:** Engineering Gate Passed · **Legal/Counsel Sign-Off Required Before Commercial Distribution**

## 1. FFmpeg Redistribution Blocker (Verified from Local Binary)
- **Observed `ffmpeg -version`:** `ffmpeg version N-128227-g4811625b5f-20261031` built with `--enable-gpl --enable-version3 --enable-libx264 --enable-libx265 --enable-libxvid`.
- **Policy Impact:** Because this local FFmpeg binary is **GPLv3**, it **cannot** be bundled directly inside a proprietary commercial desktop installer without triggering GPLv3 source-disclosure obligations.
- **Required Mitigation Before Commercial Release:**
  1. Either bundle a verified **LGPLv2.1/v3** FFmpeg build (`--disable-gpl`, using `libopenh264`, `libvpx`, `libsvtav1`), OR
  2. Treat FFmpeg as an external user-supplied system binary (`ffmpeg` on `PATH`) with clear setup instructions.

## 2. Software Bill of Materials (SBOM)
- **Python Packages:** `docs/sbom/python_packages.json` (**81** installed packages enumerated via `pip list --format=json`).
- **Notable Native/Transitive Wheels Requiring Legal Review:** `av`, `ctranslate2`, `faster-whisper`, `pillow`, `pypdf`, `python-pptx`, `reportlab`, `svglib`, `httpx`, `fastapi`, `sqlalchemy`.
- **Disclaimer:** An SBOM inventory is **not** legal clearance; founder/IP counsel must review transitive licenses and original IP assignment prior to commercial release.

## 3. Clean-Room Quarantine Exclusion
- `_quarantine/` is preserved untouched on disk for founder reference and is **excluded** from `apps/studio/dist`, `packages/python-sdk`, and all distributable archives.
