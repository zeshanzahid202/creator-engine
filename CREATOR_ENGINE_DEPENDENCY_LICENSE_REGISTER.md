# CREATOR ENGINE — DEPENDENCY & COMMERCIAL LICENSE REGISTER (DAY 1)

**Date:** December 7, 2026  
**Disclaimer:** *Preliminary engineering licensing audit. Final commercial transferability requires review by qualified IP legal counsel.*

---

## 1. System Media Binaries & Bundled Native Wheels (Critical Findings)

### 1.1 System FFmpeg & FFprobe (`N-128227-g4811625b5f-20261031`)
- **Observed Build Flags:** `--enable-gpl --enable-version3 --enable-libx264 --enable-libx265 --enable-libxvid --enable-libvidstab --enable-libaom --enable-libsvtav1 --enable-libmp3lame --enable-libopus --enable-libvpx --enable-libwebp --enable-libass --enable-libopenh264 ...`
- **License:** **GPLv3** (triggers copyleft redistribution requirements if bundled or distributed alongside proprietary software).
- **Code Coupling:** `engines/rendering/utils/ffmpeg_base.py:28,44` hardcodes `BtbN.FFmpeg.GPL`; `exporter.py:67`, `converter.py:89`, `transcoder.py:40`, `trimmer.py:53` hardcode `-c:v libx264`.

### 1.2 Why Replacing `ffmpeg.exe` Alone Does NOT Establish Commercial Compliance
1. **Bundled FFmpeg DLLs inside Python Wheels:** Day 1 wheel inspection confirmed `opencv-python==5.1.0.95` (`cv2`) bundles `opencv_videoio_ffmpeg510_64.dll` and `PyAV` (`av==19.0.2`) bundles compiled FFmpeg `.pyd` media bindings. Their exact wheel build flags (LGPL vs. GPL) and third-party notices (`cv2/LICENSE-3RD-PARTY.txt`) must be audited and documented in `THIRD_PARTY_NOTICES.md`.
2. **Patent-Encumbered Codecs:** Switching FFmpeg to `--disable-gpl` with H.264/HEVC/AAC still raises codec patent considerations (`libopenh264` relies on Cisco's prebuilt binary license conditions; hardware/OS encoders or royalty-free codecs like `libvpx`/`libaom`/`libsvtav1`/`libopus` have distinct profiles).
3. **Code Flag Dependencies:** Hardcoded `-c:v libx264` and `-preset` flags in `engines/rendering/` will fail on an LGPL FFmpeg build lacking `libx264` unless refactored to configurable codecs.

---

## 2. Preliminary Software Bill of Materials (SBOM Summary)

### 2.1 Root Workspace npm (`package-lock.json` — 250 packages)
- **License Distribution:** `MIT` (206), `ISC` (26), `Apache-2.0` (4), `BSD-3-Clause` (3), `0BSD` (1), `CC-BY-4.0` (1), `MIT AND ISC` (1), Workspace local packages lacking `"license"` field (`UNKNOWN`, 8).
- **Key Direct Packages:**
  - `react@18.3.1` / `react-dom@18.3.1` (`MIT`)
  - `react-router-dom@6.28.1` (`MIT` — **Flagged by `npm audit`: 1 High ReDoS + 1 Moderate CVE**)
  - `lucide-react@0.469.0` (`ISC`)
  - `recharts@2.15.0` (`MIT`)
  - `zustand@5.0.2` (`MIT`)
  - `vite@6.0.7` / `tailwindcss@3.4.17` (`MIT`)

### 2.2 Brand Studio npm (`apps/brand-studio/package-lock.json` — 346 packages)
- **License Distribution:** `MIT` (292), `ISC` (24), `MPL-2.0` (12 `lightningcss*`), `Apache-2.0` (5), `BSD-3-Clause` (4), `0BSD` (2), `CC-BY-4.0` (1), `BlueOak-1.0.0` (1), `(MIT OR GPL-3.0-or-later)` (1 `jszip`), `(MIT AND Zlib)` (1), `MIT AND ISC` (1), `UNKNOWN` (2: `sdk`, `@hatch/space-sdk`).
- **Key Direct Packages & Flags:**
  - `jszip@3.10.1` (`3.10.2` locked): **Dual-licensed `(MIT OR GPL-3.0-or-later)`** — commercial users must explicitly elect **MIT** in `THIRD_PARTY_NOTICES.md`.
  - `lightningcss@1.33.0` (12 platform packages via `@tailwindcss/vite`): **MPL-2.0** (weak file-level copyleft; build tool only, not shipped in client runtime, preserve notices).
  - `@hatch/space-sdk` (`file:./sdk`): **`UNKNOWN` / Unlicensed** internal shim.
  - `drizzle-orm@0.45.2` (`Apache-2.0`), `express@5.1.0` / `helmet@8.1.0` / `cors@2.8.5` / `zod@4.3.6` / `react@19.2.0` / `@tanstack/react-query@5.90.0` (`MIT`).

### 2.3 Python Environment (58 installed packages; `apps/api/requirements.txt` lists only 9)
- **Manifest Gap:** `requirements.txt` omits `faster-whisper`, `ctranslate2`, `onnxruntime`, `av`, `scenedetect`, `opencv-python`, `httpx`, `playwright`, `numpy`, `scipy`, `pandas`, `yt-dlp`.
- **Key Packages & Flags:**
  - `fastapi==0.163.1`, `pydantic==2.14.3`, `SQLAlchemy==2.1.9`, `aiosqlite==0.22.1`, `alembic==1.20.1`, `PyJWT==2.15.1`, `faster-whisper==1.2.1`, `ctranslate2==4.9.0`, `onnxruntime==1.32.0`: **MIT**.
  - `uvicorn==0.54.0`, `av==19.0.2`, `scenedetect==0.7.3`, `httpx==0.28.1`, `starlette==1.10.0`: **BSD-3-Clause**.
  - `opencv-python==5.1.0.95`, `huggingface_hub==2.4.0`, `tokenizers==0.23.3`, `playwright==1.60.0`, `python-multipart==0.0.34`: **Apache-2.0**.
  - `cryptography==50.0.2`: **Apache-2.0 OR BSD-3-Clause**.
  - `certifi==2026.10.23`, `tqdm==4.70.1`: **MPL-2.0** / **MPL-2.0 AND MIT**.
  - `yt-dlp==2026.10.26` (**Unlicense**) & `free_proxy==1.3.1` (**MIT**): Installed in local Python environment though unused by app code — exclude from commercial containers.
  - `ctranslate2`: Includes `cudnn64_9.dll` & `libiomp5md.dll` (third-party runtime redistributables; verify notice compliance if bundled).

---

## 3. Redistribution & Transfer Risk Register

| Risk ID | Component | Risk Level | Description |
| :--- | :--- | :---: | :--- |
| **LIC-01** | System `ffmpeg.exe` (`BtbN.FFmpeg.GPL`) + `libx264` | **HIGH** | GPLv3 binary cannot be bundled into proprietary distribution without GPLv3 obligations. |
| **LIC-02** | `@hatch/space-sdk` & Hatch-origin `apps/brand-studio` | **HIGH** | Unlicensed local shim + unarchived Hatch ToS ownership rights. |
| **LIC-03** | Bundled FFmpeg DLLs (`cv2` / `PyAV`) & `libopenh264` | **MEDIUM** | Replacing `ffmpeg.exe` alone leaves wheel-bundled FFmpeg libraries and codec patents unverified. |
| **LIC-04** | Hardcoded `images.unsplash.com` URLs | **MEDIUM** | External asset hotlinks without embedded license provenance. |
| **LIC-05** | `jszip` (`MIT OR GPL-3.0-or-later`) & `MPL-2.0` pkgs | **LOW** | Safe once MIT election and MPL notices are explicitly recorded. |
| **LIC-06** | `react-router-dom@6.28.1` CVEs | **MEDIUM** | Known security advisories (`npm audit` exit 1). |

---

## 4. Day 2 Empirical Verification Updates (December 7, 2026)

- **`PyAV` (`av==19.0.2`, `BSD-3-Clause`):** Audited `av-19.0.2.dist-info` wheel contents. Bundled DLLs include `avcodec-63`, `avdevice-63`, `avfilter-12`, `avformat-63`, `avutil-61`, `libSvtAv1Enc`, `libdav1d`, `libopus`, `libvpx`, `libwebp`, `libwebpmux`, `libvmaf`, `libvpl`, `libiconv-2`, `libgcc_s_seh-1`, `libstdc++-6`, and `libwinpthread-1`. **No `x264`/`x265` GPL encoder DLLs are bundled in `av`**, keeping PyAV's default wheel build LGPL/permissive-compatible subject to standard LGPL dynamic-library notice obligations.
- **`opencv-python==5.1.0.95` (`MIT` wrapper / `Apache-2.0` OpenCV):** Inspected `cv2/LICENSE.txt` (`MIT`) and `cv2/LICENSE-3RD-PARTY.txt` (`Apache-2.0`; lines 243–840 cover FFmpeg redistribution in `opencv_videoio_ffmpeg510_64.dll` under LGPL/GPL notice terms). Production containers must dynamically link or swap to LGPL-verified `opencv-python-headless` with complete `THIRD_PARTY_NOTICES.md` attribution.
- **System `ffmpeg.exe` & Codec Patent Scope:** Re-confirmed `--enable-gpl --enable-version3` plus `--enable-libx264 --enable-libx265 --enable-libxvid --enable-libvidstab --enable-libopenh264`. Commercial SaaS/binary distribution requires replacing the host GPLv3 binary with an LGPL `--disable-gpl` build (`libvpx`/`libsvtav1`/`libopus` or licensed H.264/H.265 via MPEG LA / Via LA / Cisco OpenH264 terms).
- **`jszip@3.10.2` & `MPL-2.0` Verification:** Verified in `apps/brand-studio/package-lock.json`: `jszip@3.10.2` carries `(MIT OR GPL-3.0-or-later)` (**elect MIT** explicitly); `lightningcss@1.33.0` and `lightningcss-win32-x64-msvc@1.33.0` carry `MPL-2.0` (build-time CSS processor only via `@tailwindcss/vite`; does not infect application source).
- **`npm audit --json` Baseline:**
  - Root workspace (`exit 1`): `2` vulnerabilities (`1 high`: `react-router` `6.0.0 - 7.18.2`; `1 moderate`: `react-router-dom` `6.0.0-alpha.0 - 7.17.0`; locked `6.30.6`). Patching queued for security/dependency remediation milestone (PKR 0, offline upgrade deferred until scheduled npm maintenance window).
  - `apps/brand-studio` (`exit 0`): `0` vulnerabilities (`total: 0`).

---

## 5. Day 3 Security Dependency & Crypto Verification (December 7, 2026)

- **Argon2id Implementation (`cryptography==50.0.2`, `Apache-2.0 OR BSD-3-Clause`):** Password hashing implemented using native Rust-backed `cryptography.hazmat.primitives.kdf.argon2.Argon2id` already present in the local Python environment—zero new package installs, PKR 0 cost, permissive Apache-2.0/BSD-3-Clause license compatibility.
- **Commercial Transfer Status:** FFmpeg GPLv3 binary, H.264/H.265 codec patent review, `cv2`/`PyAV` attribution notices, `react-router-dom` upgrade, and Hatch ToS clearance remain open commercial gates before buyer transfer.
