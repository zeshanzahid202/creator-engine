# CREATOR ENGINE — THIRD-PARTY SOFTWARE NOTICES

**Generated:** December 17, 2026 (`v1.1.0-RC.3` Visual Reinvention + Electron Desktop Checkpoint)  
**Machine-Readable Companions:** [`SBOM_PYTHON.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_PYTHON.cdx.json), [`SBOM_NODE.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_NODE.cdx.json), [`SBOM_MEDIA_RUNTIME.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_MEDIA_RUNTIME.cdx.json), [`SBOM_RELEASE_RC3.cdx.json`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/SBOM_RELEASE_RC3.cdx.json)

> [!NOTE]
> Notices below reflect verified package metadata across `81` installed Python distributions, monorepo + desktop npm entries (`package-lock.json` `294` entries + `apps/desktop/package-lock.json` `290` entries, including clean-room MIT/BSD/ISC OSS dependencies `konva@10.14.0`, `wavesurfer.js@8.1.2`, `marked@18.4.2`, `react-resizable-panels@4.27.4`, `cmdk@1.1.1`, `lucide-react@1.93.0`, `electron@40.10.2`, `electron-builder@26.18.0`, plus MIT-attributed utilities adapted from `Augani/openreel-video`), `346` isolated `apps/brand-studio` npm entries (excluded from deliverables), and `12` media/codec/native binary entries. Any component without clear SPDX or license metadata is explicitly marked **`NOASSERTION`** rather than guessed. Notice corrections supersede inaccurate legacy claims in `licenses/ATTRIBUTION.md` (`MediaPipe` and `Fabric.js` are NOT bundled).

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

## 2. Node.js / Frontend & Desktop Workspaces (`SBOM_NODE.cdx.json` — 930 Entries)

### 2.1 Root Monorepo (`package-lock.json` — 294 Entries) & Desktop Wrapper (`apps/desktop/package-lock.json` — 290 Entries)
- **React (`18.3.1`)**, **React DOM (`18.3.1`)**, **React Router / React Router DOM (`7.18.7`)**, **Recharts**, **Zustand (`5.0.2`)**, **Vite (`6.4.6`)**, **Tailwind CSS (`3.4.17`)**, **PostCSS**, **Autoprefixer**, **Concurrently**, **@vitejs/plugin-react** — **MIT**
- **Konva (`10.14.0`, `konvajs/konva`)** — **MIT** *(Original work Copyright (C) 2011 - 2013 by Eric Rowell (KineticJS); Modified work Copyright (C) 2014 - present by Anton Lavrenov (Konva). Used for interactive HTML5 Canvas layer drag/resize/rotation stage in `apps/studio`.)*
- **Marked (`18.4.2`, `markedjs/marked`)** — **MIT** *(Copyright (c) 2018+, MarkedJS; Copyright (c) 2011-2018, Christopher Jeffrey (chjj). Used for Rich-Text Markdown live preview and HTML export in `WritingStudioPanel`.)*
- **OpenReel Video Snapping & Timeline Utilities (`Augani/openreel-video`, commit `d6bbac4ff99ed810877aaaea314d58042a3733c8`)** — **MIT** *(Copyright (c) 2024-2026 Augustus Otu and Contributors. Adapted into `packages/scene-engine/src/snappingAndTimeline.ts` for object/grid smart snap guides and multi-clip interval split/overlap logic.)*
- **React Resizable Panels (`4.27.4`)** — **MIT** *(Copyright (c) Brian Vaughn. Used for resizable 3-column studio dock panels in `apps/studio`.)*
- **cmdk (`1.1.1`)** — **MIT** *(Copyright (c) Paco Coursey. Used for accessible `Ctrl+K` Global Command Palette in `apps/studio`.)*
- **Electron (`40.10.2`)** & **electron-builder (`26.18.0`)** — **MIT** *(OpenJS Foundation / GitHub Inc. and electron-builder contributors. Used for native Windows Desktop packaging & sandboxed IPC shell in `apps/desktop`; Chromium/Electron bundled binary notices preserved inside packaged `LICENSES.chromium.html` & `LICENSE.electron.txt`.)*
- **WaveSurfer.js (`8.1.2`, `katspaugh/wavesurfer.js`)** — **BSD-3-Clause** *(Copyright (c) 2012-2023, katspaugh and contributors. Used with included `regions` plugin for interactive audio waveform playback and trim region editing in `apps/studio`.)*
- **Lucide React (`1.93.0` in `apps/studio`, `0.469.0` in `apps/website`)** — **ISC**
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
