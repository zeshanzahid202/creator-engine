# CREATOR ENGINE — THIRD-PARTY SOFTWARE NOTICES

**Generated:** December 8, 2026 (Week 1, Day 4)  
**Machine-Readable Companions:** [`SBOM_PYTHON.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_PYTHON.cdx.json), [`SBOM_NODE.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_NODE.cdx.json), [`SBOM_MEDIA_RUNTIME.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_MEDIA_RUNTIME.cdx.json)

> [!NOTE]
> Notices below reflect verified package metadata across `81` installed Python distributions, `251` root monorepo npm entries, `346` isolated `apps/brand-studio` npm entries, and `12` media/codec/native binary entries. Any component without clear SPDX or license metadata is explicitly marked **`NOASSERTION`** rather than guessed. Notice corrections supersede inaccurate legacy claims in `licenses/ATTRIBUTION.md` (which previously listed uninstalled packages `MediaPipe`, `WaveSurfer.js`, `Motion`, and `Fabric.js`).

---

## 1. Python Backend & Engine Libraries (`SBOM_PYTHON.cdx.json` — 81 Distributions)

### Core API, Database, Validation & Auth
- **FastAPI (`0.163.1`)**, **Pydantic (`2.14.3`)**, **SQLAlchemy (`2.1.9`)**, **aiosqlite (`0.22.1`)**, **alembic (`1.20.1`)**, **PyJWT (`2.15.1`)**, **pytest (`9.2.0`)**, **anyio (`4.16.0`)** — **MIT**
- **Uvicorn (`0.54.0`)**, **Starlette (`1.10.0`)**, **HTTPX (`0.28.1`)** — **BSD-3-Clause**
- **python-multipart (`0.0.34`)** — **Apache-2.0**
- **cryptography (`50.0.2`)** — **Apache-2.0 OR BSD-3-Clause** (used for Argon2id password hashing & cryptographic primitives)
- **certifi (`2026.10.23`)** — **MPL-2.0**

### Media Processing, Vision & AI Runtime Libraries
- **faster-whisper (`1.2.1`)**, **ctranslate2 (`4.9.0`)**, **onnxruntime (`1.32.0`)** — **MIT** *(Note: `ctranslate2` bundles `ctranslate2.dll`, `cudnn64_9.dll`, and `libiomp5md.dll`; third-party vendor EULAs for cuDNN and Intel OpenMP require review before binary redistribution — marked `NOASSERTION` in commercial redistribution checks.)*
- **PyAV / `av` (`19.0.2` — UNUSED / OPTIONAL IN CLEAN-ROOM CORE)** — **BSD-3-Clause** *(Correction verified 2026-12-16: Prebuilt PyPI `av 19.0.2` wheel on workstation bundles `av.libs/libx264-165-*.dll` and `libx265-*.dll` [GPL-2.0-or-later] alongside LGPL `avcodec-63` libs. Creator Engine core does NOT import `av`; keep `av` commented out in `apps/api/requirements.txt` or compile `av` strictly against `--disable-gpl --disable-nonfree` LGPL FFmpeg.)*
- **PySceneDetect / `scenedetect` (`0.7.3`)** — **BSD-3-Clause**
- **OpenCV / `opencv-python` (`5.1.0.95`)** — **Apache-2.0** *(PyPI packaging notice MIT; includes `cv2.pyd` and `opencv_videoio_ffmpeg510_64.dll` subject to `cv2/LICENSE-3RD-PARTY.txt` GNU LGPL v2.1 notice duties.)*
- **Playwright (`1.60.0`)**, **huggingface_hub (`2.4.0`)**, **tokenizers (`0.23.3`)** — **Apache-2.0**
- **NumPy**, **SciPy**, **Pandas** — **BSD-3-Clause**
- **tqdm (`4.70.1`)** — **MPL-2.0 AND MIT**

### Undeclared Local Environment Packages (Excluded from Production Manifests)
- **`yt-dlp` (`2026.10.26`)** (`Unlicense`) and **`free_proxy` (`1.3.1`)** (`MIT`): Present in workstation Python environment but unused by Creator Engine runtime and excluded from commercial delivery containers.

*(All 81 Python distributions with exact version, `purl`, and raw license metadata are enumerated in `SBOM_PYTHON.cdx.json`.)*

---

## 2. Node.js / Frontend Workspaces (`SBOM_NODE.cdx.json` — 597 Entries)

### 2.1 Root Monorepo (`package-lock.json` — 251 Entries)
- **React (`18.3.1`)**, **React DOM (`18.3.1`)**, **React Router / React Router DOM (`7.18.7`)**, **Recharts**, **Zustand (`5.0.2`)**, **Vite (`6.4.6`)**, **Tailwind CSS (`3.4.17`)**, **PostCSS**, **Autoprefixer**, **Concurrently**, **@vitejs/plugin-react** — **MIT**
- **Lucide React (`0.469.0`)** — **ISC**
- Workspace internal modules lacking standalone package `"license"` fields — **`NOASSERTION`** (covered under Creator Engine project IP)

### 2.2 Isolated Legacy Sandbox (`apps/brand-studio/package-lock.json` — 346 Entries, Excluded from Deliverable)
- **React (`19.2.0`)**, **Express (`5.1.0`)**, **Helmet (`8.1.0`)**, **CORS (`2.8.5`)**, **Zod (`4.3.6`)**, **@tanstack/react-query (`5.90.0`)**, **Recharts (`2.15.3`)** — **MIT**
- **drizzle-orm (`0.45.2`)** — **Apache-2.0**
- **JSZip (`3.10.2`)** — **Dual-licensed `(MIT OR GPL-3.0-or-later)`** — **Creator Engine explicitly elects the `MIT` license.**
- **Lightning CSS (`1.33.0` platform bindings)** — **MPL-2.0** *(Build-time CSS compiler via `@tailwindcss/vite`; source notices preserved; unmodified MPL-2.0 component.)*
- **`@hatch/space-sdk` / `sdk` local shim** — **`NOASSERTION`** *(Isolated inside excluded `apps/brand-studio/` boundary.)*

*(All 597 Node entries across root and isolated `apps/brand-studio` are enumerated in `SBOM_NODE.cdx.json`.)*

---

## 3. External Media Runtime & Codecs (`SBOM_MEDIA_RUNTIME.cdx.json` — 12 Entries)

- **FFmpeg & FFprobe (`N-128227-g4811625b5f-20261031` host binary):** Compiled with `--enable-gpl --enable-version3` (**GPL-3.0-or-later**). Not bundled in Creator Engine source; runtime execution is decoupled via `FFMPEG_PATH` / `FFPROBE_PATH` and gated by `MEDIA_REQUIRE_LGPL` and `MEDIA_ALLOW_GPL_CODECS`. Commercial deployments must supply an `--disable-gpl --disable-nonfree` LGPL build.
- **Royalty-Free WebM Adapters:** `libvpx-vp9` / `libvpx`, `libopus`, `libvorbis` (**BSD-3-Clause**); `libsvtav1` / `libaom-av1` (**BSD-2-Clause / AOM-1.0**).
- **Configurable H.264/AAC Adapters:** `libopenh264` (**BSD-2-Clause** source; Cisco prebuilt binary/patent terms require acquirer review), `aac` (**LGPL** FFmpeg implementation; AAC patent advisory), `libx264` (**GPL-2.0-or-later** — disabled by default via `MEDIA_ALLOW_GPL_CODECS=false`).

---

## 4. Typography & Visual Assets

- **External Stock Imagery:** None shipped in deliverable frontend (`apps/website`, `apps/dashboard`, `apps/studio`). All Unsplash hotlinks were removed on Day 4 and replaced with original local procedural SVG previews (`packages/shared/sampleMedia.js`).
- **Fonts:** External `fonts.googleapis.com` stylesheet links were removed from deliverable HTML entrypoints; default typography relies cleanly on platform `system-ui` / `monospace` stacks. Any future self-hosted webfont pack (`Inter`, `Space Grotesk`, `JetBrains Mono`) will ship under SIL Open Font License (`OFL-1.1`) with preserved font notices.
