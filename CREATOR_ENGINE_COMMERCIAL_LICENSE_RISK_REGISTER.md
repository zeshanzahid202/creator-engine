# CREATOR ENGINE — COMMERCIAL LICENSE RISK REGISTER

**Date:** December 8, 2026  
**Scope:** Week 1, Day 4 — Complete License, Codec, Native Binary, AI Runtime & Dependency Risk Evaluation  
**Backing Data:** [`SBOM_PYTHON.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_PYTHON.cdx.json), [`SBOM_NODE.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_NODE.cdx.json), [`SBOM_MEDIA_RUNTIME.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_MEDIA_RUNTIME.cdx.json)  
**Disclaimer:** *Technical due-diligence engineering assessment. Not legal advice. Counsel must sign off on GPL boundaries, codec patents, and Hatch ToS before closing.*

---

## 1. Risk Summary Matrix

| Risk ID | Component / Category | Current Observed License / Issue | Severity | Status (End of Day 4) | Mitigation & Commercial Clearance Path |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **COM-01** | **Host `ffmpeg.exe` / `ffprobe.exe` (`N-128227`)** | Compiled with `--enable-gpl --enable-version3` (**GPLv3**) | **CRITICAL** | **Code Decoupled; Binary Open** | Hardcoded `BtbN.FFmpeg.GPL` WinGet lookup & unconditional `libx264` removed. Added `FFMPEG_PATH`, `MEDIA_ALLOW_GPL_CODECS=false`, and `MEDIA_REQUIRE_LGPL` gate. **Still required:** swap host GPL binary with an `--disable-gpl --disable-nonfree` LGPL build before shipping or bundling. |
| **COM-02** | **Codec Patents (`libx264`, H.264/AVC, HEVC, AAC)** | MPEG LA / Via LA / Sisvel patent portfolios; Cisco `libopenh264` binary EULA conditions | **HIGH** | **Adapter-Isolated** | Royalty-free `.webm` (`libvpx-vp9` + `libopus`) implemented and verified. Non-GPL `libopenh264` + `aac` configured as non-GPL MP4 adapter; `libx264` disabled by default (`MEDIA_ALLOW_GPL_CODECS=false`). Counsel must confirm patent coverage/Cisco EULA or select WebM/AV1-only default for buyer. |
| **COM-03** | **`apps/brand-studio/` + `@hatch/space-sdk`** | Hatch-origin export; `@hatch/space-sdk` carries no explicit open-source license (`NOASSERTION`) | **HIGH** | **Excluded / Isolated** | Explicitly excluded from acquisition deliverable (`CREATOR_ENGINE_IP_BOUNDARY_REGISTER.md`). Clean-room `apps/studio/` and `packages/*` started with zero Hatch code reuse. |
| **COM-04** | **`opencv-python==5.1.0.95` (`cv2`) Bundled FFmpeg DLL** | `opencv_videoio_ffmpeg510_64.dll` (bundled inside Python wheel; LGPL/GPL third-party notices in `cv2/LICENSE-3RD-PARTY.txt`) | **MEDIUM-HIGH** | **Audited & Documented** | PyAV (`av==19.0.2`) audited cleanly (`BSD-3-Clause` + LGPL libs, zero `x264`/`x265`). OpenCV's bundled `opencv_videoio_ffmpeg510_64.dll` requires LGPL compliance review / swapping to LGPL-verified `opencv-python-headless` or container source build before binary distribution. |
| **COM-05** | **`ctranslate2==4.9.0` Bundled Vendor DLLs** | `cudnn64_9.dll` (NVIDIA cuDNN EULA) + `libiomp5md.dll` (Intel OpenMP EULA) | **MEDIUM** | **Audited & Documented** | Optional AI transcription dependency (`faster-whisper`). Do not redistribute NVIDIA cuDNN / Intel OpenMP binaries without preserving EULA notices or running CPU-only runtime free of NVIDIA redistribution restrictions. |
| **COM-06** | **`jszip@3.10.2` (`apps/brand-studio`)** | Dual-licensed `(MIT OR GPL-3.0-or-later)` | **LOW (Mitigated)** | **Elected MIT (Dev)** | Recorded explicit **MIT** election in `THIRD_PARTY_NOTICES.md`; only present in isolated `apps/brand-studio/`. |
| **COM-07** | **`lightningcss` (`12` pkgs) & `certifi` / `tqdm`** | `MPL-2.0` (`lightningcss`, `certifi`, `tqdm`) | **LOW** | **Compliant w/ Notice** | Build/utility scope; file-level MPL-2.0 source link / notice preserved in `THIRD_PARTY_NOTICES.md`. |
| **COM-08** | **Unused Env Packages (`yt-dlp`, `free_proxy`) & Undeclared Deps** | Python env contains `81` packages vs `9` in `apps/api/requirements.txt`; includes `yt-dlp` (`Unlicense`) | **MEDIUM** | **Inventoried in SBOM** | Exclude `yt-dlp` and `free_proxy` from production containers (`scope: optional`, tagged `unused-dev-package`). Lock exact production runtime manifest before buyer delivery. |
| **COM-09** | **External Stock Assets & Fonts** | Previously: 6 dashboard Unsplash URLs & Google Fonts stylesheet links | **RESOLVED** | **Clean (Day 4)** | Purged all Unsplash URLs (`packages/shared/sampleMedia.js` local SVGs) and removed external `fonts.googleapis.com` stylesheet links from deliverable HTML entrypoints. |
| **COM-10** | **`react-router-dom@6.30.6` Advisories** | Previously: 1 High + 1 Moderate CVE | **RESOLVED** | **Patched (Day 4)** | Upgraded cleanly to `react-router-dom@7.18.7`; `npm audit` returns `0` vulnerabilities on both root and `apps/brand-studio`. |

---

## 2. Explicit Scope Notes on AI Models & Optional Runtimes

- **Whisper / Faster-Whisper (`MIT`), PySceneDetect (`BSD-3-Clause`), ONNX Runtime (`MIT`), Tokenizers (`Apache-2.0`):** Code libraries are permissively licensed, while downloaded open model weights (e.g., HuggingFace Faster-Whisper / Silero weights cached locally on first download and excluded from Git via `.gitignore`) have model-specific licenses (e.g., OpenAI Whisper `MIT`) that must be verified if pre-bundled rather than fetched dynamically by the buyer.
- **Uninstalled Legacy Attribution Claims:** Prior `licenses/ATTRIBUTION.md` cited `MediaPipe`, `WaveSurfer.js`, `Motion`, and `Fabric.js`. None of those 4 packages are present in active Python/Node manifests (`SBOM_PYTHON.cdx.json` / `SBOM_NODE.cdx.json`) and are accurately corrected in [`THIRD_PARTY_NOTICES.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/THIRD_PARTY_NOTICES.md).
