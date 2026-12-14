# Creator Engine — Commercial, Legal & Acquisition Blockers Register (`docs/COMMERCIAL_BLOCKERS.md`)

**Status Legend:**  
- **Technically Functional:** Verified running in local tests/builds at PKR 0.  
- **Distribution / IP Blocker:** Unresolved legal, licensing, patent, or corporate assignment item requiring founder or IP counsel clearance prior to closing an exclusive IP acquisition.

---

## 1. Critical Open Acquisition Blockers (Must Clear Before Closing)

| ID | Category | Affected Component | Current Status | Required Resolution for Exclusive Sale |
| :---: | :--- | :--- | :--- | :--- |
| **CB-01** | **Copyleft Runtime Binary** | Host `BtbN.FFmpeg.GPL` binary (`ffmpeg.exe`, `ffprobe.exe`) compiled with `--enable-gpl --enable-version3` | Technically Functional (dev test), **Restricted from Commercial Redistribution** | Do **not** bundle host GPLv3 binaries into commercial distribution; configure buyer deployment with an audited **LGPLv2.1+ FFmpeg build** or rely on customer-installed PATH binary. Runtime already supports `FFMPEG_PATH`, `MEDIA_REQUIRE_LGPL=true`, and royalty-free WebM defaults (`libvpx-vp9` / `libopus`). |
| **CB-02** | **Codec Patents & OpenH264 Terms** | H.264 / HEVC / AAC MP4 encoding (`libx264`, `libopenh264`, native encoders) | **Pending Legal Review** | Evaluating MPEG-LA/Via LA patent exposure for H.264/AAC commercial products; if using Cisco OpenH264 binary redistribution, comply with Cisco's binary license terms or default deliverables to royalty-free **WebM VP9 + Opus** (`MEDIA_VIDEO_CODEC=libvpx-vp9`) where buyer policy dictates. |
| **CB-03** | **Python Native Media DLLs** | `opencv-python` (`opencv_videoio_ffmpeg*.dll`), `av` (PyAV FFmpeg wheels), `ctranslate2` (`cudnn64_9.dll`, `libiomp5md.dll`) | **Pending Legal & SBOM Clearance** | `SBOM_MEDIA_RUNTIME.cdx.json` & `CREATOR_ENGINE_COMMERCIAL_LICENSE_RISK_REGISTER.md` flag transitive LGPL/GPL/proprietary runtime DLLs inside Python packages. Counsel must review wheel build flags (`av` / `opencv`) before shipping frozen desktop/container images. |
| **CB-04** | **Hatch-Origin Code Quarantine** | `apps/brand-studio/` (`@hatch/space-sdk` and associated app code) | **Isolated / Excluded from Clean-Room IP** | Do **not** represent `apps/brand-studio` as transferable founder IP unless written export/assignment rights under Hatch Terms of Service are obtained. Clean-room `apps/studio` + `packages/*` has **0** `@hatch` references (`git grep` verified). |
| **CB-05** | **Founder IP Assignment & Provenance** | Clean-room codebase (`apps/studio`, `apps/api`, `packages/*`, `engines/*`) | **Pre-Transaction Governance Needed** | Baseline git history began on `aa68e00` (`dev/acquisition-mvp`). Execute formal founder IP Assignment Deed, confirm zero contractor encumbrances, and detach parent-company `UniEraX` branding via `@creator-engine/shared-contracts` white-label config before closing. |
| **CB-06** | **JSZip Dual-License Selection** | Dashboard/legacy dependency (`jszip`: MIT or GPLv3) | **Low Risk / Documented** | Elect MIT option in `THIRD_PARTY_NOTICES.md` and preserve MIT copyright notice. |
| **CB-07** | **Playwright / Real-Browser CI Binary** | Local Playwright Chromium binary not installed offline (`Executable doesn't exist`) | **Environment Setup Item** | Install Playwright Chromium browser in buyer CI (`npx playwright install chromium`) to automate headless browser tests in CI; E2E browser smoke verified externally during Day 6 QA via agent WebView. |

---

## 2. Explicit Scope Clarification (Honesty Guarantee)

- **No legal clearance is claimed** by SBOM generation or runtime codec toggles alone (`FFMPEG_PATH` / `MEDIA_REQUIRE_LGPL`).
- **Brand Studio (`apps/brand-studio`)** remains cleanly quarantined for local regression reference only and is excluded from the clean-room transferable SDK/Studio IP boundary.
- **Zero UniEraX parent-product entanglement:** Creator Engine runs independently of UniEraX's remaining six planned products.
