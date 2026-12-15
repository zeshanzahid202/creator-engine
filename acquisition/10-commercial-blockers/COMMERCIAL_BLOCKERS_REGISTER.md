# Commercial & Distribution Blockers Register

See [`docs/COMMERCIAL_BLOCKERS.md`](../../docs/COMMERCIAL_BLOCKERS.md) for the complete mitigation plan and legal review checklist.

## Open Items Gating External Commercial Distribution
1. **CB-01 (GPLv3 FFmpeg Binary):** Host `ffmpeg.exe` / `ffprobe.exe` is GPLv3. Replace with audited LGPLv2.1+ build or enforce system PATH delegation (`MEDIA_REQUIRE_LGPL=true`).
2. **CB-02 (H.264/HEVC/AAC Patents & OpenH264):** Clear MPEG-LA / Cisco OpenH264 licensing or default commercial exports to royalty-free WebM VP9/Opus.
3. **CB-03 (Native Python Wheel DLLs):** Audit `opencv-python`, `PyAV`, `ctranslate2` runtime DLL redistribution terms (`SBOM_MEDIA_RUNTIME.cdx.json`).
4. **CB-04 (Hatch Quarantine):** Keep `apps/brand-studio/` (`@hatch/space-sdk`) excluded from transferable asset scope unless Hatch written assignment/ToS clearance is obtained.
5. **CB-05 (Founder IP Assignment Deed):** Execute formal IP assignment agreement establishing ownership chain prior to `aa68e00`.
