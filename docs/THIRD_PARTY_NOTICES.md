# Creator Engine — Third-Party Software & Dependency Notices (`docs/THIRD_PARTY_NOTICES.md`)

**Synchronized Date:** 2026-12-17 (`Creator Engine v1.1.0-RC.3`, Visual Reinvention + Electron Desktop Checkpoint)  
**Authoritative Root Mirror:** Mirrors [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md) and verified CycloneDX 1.5 inventories:  
- [`SBOM_RELEASE_RC3.cdx.json`](../SBOM_RELEASE_RC3.cdx.json) (clean-room deliverable components excluding `apps/brand-studio`)  
- [`SBOM_PYTHON.cdx.json`](../SBOM_PYTHON.cdx.json) (`81` Python distributions)  
- [`SBOM_NODE.cdx.json`](../SBOM_NODE.cdx.json) (`930` root monorepo, desktop wrapper, + isolated legacy Node entries)  
- [`SBOM_MEDIA_RUNTIME.cdx.json`](../SBOM_MEDIA_RUNTIME.cdx.json) (`12` media/codec runtime entries)

> **Integrity Notice:** Package metadata below reflects verified workstation and lockfile versions (`2026-12-17`), explicitly preserving upstream notices and removing inaccurate legacy claims (`MediaPipe`, `Fabric.js`, and `Motion` are not installed or bundled; `konva@10.14.0` [MIT], `wavesurfer.js@8.1.2` [BSD-3-Clause], `marked@18.4.2` [MIT], `react-resizable-panels@4.27.4` [MIT], `cmdk@1.1.1` [MIT], `lucide-react@1.93.0` [ISC], `electron@40.10.2` [MIT], `electron-builder@26.18.0` [MIT], and MIT utilities from `Augani/openreel-video` are integrated and attributed in `v1.1.0-RC.3`).

---

## 1. Python Backend, Database & Engine Libraries (`SBOM_PYTHON.cdx.json` + Day 12 Manifest Sync)

- **Web, Schema & Database (`MIT` / `BSD-3-Clause` / `Apache-2.0`):** `fastapi` (`0.163.1`, MIT), `pydantic` (`2.14.3`, MIT), `sqlalchemy` (`2.1.9`, MIT), `aiosqlite` (`0.22.1`, MIT), `alembic` (`1.20.1`, MIT), `PyJWT` (`2.15.1`, MIT), `pytest` (`9.2.0`, MIT), `anyio` (`4.16.0`, MIT), `uvicorn` (`0.54.0`, BSD-3-Clause), `starlette` (`1.10.0`, BSD-3-Clause), `httpx` (`0.28.1`, BSD-3-Clause), `python-multipart` (`0.0.34`, Apache-2.0). *(All core runtime dependencies verified synced in `apps/api/requirements.txt` as of Day 12.)*
- **Security & Certificates:** `cryptography` (`50.0.2`, `Apache-2.0 OR BSD-3-Clause` — RFC-9106 Argon2id & cryptographic primitives), `certifi` (`2026.10.23`, `MPL-2.0`).
- **Rendering, Numerics & Optional Media Analysis:**
  - `numpy` (`2.5.5`, BSD-3-Clause)
  - `opencv-python` (`5.1.0.95` / `cv2 5.1.0`, Apache-2.0 wrapper + bundled `opencv_videoio_ffmpeg510_64.dll` governed by GNU LGPL v2.1 in `cv2/LICENSE-3RD-PARTY.txt`)
  - `av` / `PyAV` (`19.0.2`, BSD-3-Clause wrapper — **OPTIONAL / NOT IMPORTED BY CORE**: audited on 2026-12-16 and confirmed prebuilt PyPI Windows wheel bundles `libx264-165-*.dll` & `libx265-*.dll` [GPL] inside `av.libs/`; exclude `av` from commercial clean-room images unless rebuilt against `--disable-gpl` LGPL FFmpeg)
  - `scenedetect` (`0.7.3`, BSD-3-Clause)
  - `faster-whisper` (`1.2.1`, MIT) + `ctranslate2` (`4.9.0`, MIT — transitive optional `cudnn64_9.dll` / `libiomp5md.dll` vendor EULAs apply if GPU/Windows binaries redistributed)
  - `playwright` (`1.60.0`, Apache-2.0), `huggingface_hub` (`2.4.0`, Apache-2.0), `tokenizers` (`0.23.3`, Apache-2.0), `tqdm` (`4.70.1`, `MPL-2.0 AND MIT`).

---

## 2. Node.js / Frontend Workspaces (`SBOM_NODE.cdx.json`)

### Clean-Room Deliverable, Root Workspaces & Desktop App (`apps/desktop`)
- **MIT:** `react` (`18.3.1`), `react-dom` (`18.3.1`), `react-router` / `react-router-dom` (`7.18.7`), `recharts`, `zustand` (`5.0.2`), `vite` (`6.0.7` / `6.4.6`), `tailwindcss` (`3.4.17`), `postcss` (`8.4.49`), `autoprefixer` (`10.4.20`), `concurrently` (`10.0.7`), `@vitejs/plugin-react` (`4.3.4`), `typescript` (`5.9.3`), `konva` (`10.14.0` — Anton Lavrenov / Eric Rowell), `marked` (`18.4.2` — MarkedJS / Christopher Jeffrey), `react-resizable-panels` (`4.27.4` — Brian Vaughn), `cmdk` (`1.1.1` — Paco Coursey), `electron` (`40.10.2` — OpenJS Foundation / GitHub Inc., bundled Chromium notices shipped inside app directory), `electron-builder` (`26.18.0` — build toolchain), plus MIT snapping/timeline utilities adapted from `Augani/openreel-video` (`d6bbac4ff99ed810877aaaea314d58042a3733c8`, Copyright 2024-2026 Augustus Otu and Contributors).
- **BSD-3-Clause:** `wavesurfer.js` (`8.1.2` — Copyright 2012-2023 katspaugh and contributors).
- **ISC:** `lucide-react` (`1.93.0` in `apps/studio`, `0.469.0` in `apps/website`).
- **MIT (Explicit Election from Dual `(MIT OR GPL-3.0-or-later)`):** `jszip` (`3.10.1` / `3.10.2` in legacy dashboard).
- **Proprietary Clean-Room Packages:** `@creator-engine/{studio,shared-contracts,scene-engine,brand-engine,sdk}` (`1.0.0`, UniEraX), `@creator-engine/desktop` (`1.1.0-RC.3`, UniEraX).

### Quarantined Legacy Reference (`apps/brand-studio` — Excluded from `SBOM_RELEASE_RC1.cdx.json` & Release Archive)
- Excluded dependencies (`drizzle-orm`, `express`, `helmet`, `zod`, `@tanstack/react-query`, `lightningcss` MPL-2.0, `@hatch/space-sdk` shim) are **not** included in clean-room distributions.

---

## 3. External Media Binaries & Codecs (`SBOM_MEDIA_RUNTIME.cdx.json`)
- **Host Dev `ffmpeg` / `ffprobe` (`N-128227-g4811625b5f-20261031`):** `GPL-3.0-or-later` (`BtbN.FFmpeg.GPL`). **Excluded from distribution ZIP.** Buyers must supply an LGPLv2.1+ (`--disable-gpl --disable-nonfree`) FFmpeg runtime (`MEDIA_REQUIRE_LGPL=true`).
- **Royalty-Free Codecs:** `libvpx-vp9` / `libvpx`, `libopus`, `libvorbis` (`BSD-3-Clause`), `libsvtav1` / `libaom` (`BSD-2-Clause / AOM-1.0`).
- **Restricted / Patent-Reviewed Optional Codecs:** `libx264` / `libx265` (`GPL-2.0-or-later`, disabled via `MEDIA_ALLOW_GPL_CODECS=false`), `libopenh264` (`BSD-2-Clause` source / Cisco binary terms), `aac` (LGPL FFmpeg implementation; Via LA patent review advisory).

---

## 4. Typography & Media Assets
- **Zero external stock image hotlinks** and **zero external Google Fonts links** ship in deliverable frontends; local assets use procedural SVGs and system typography stacks.
