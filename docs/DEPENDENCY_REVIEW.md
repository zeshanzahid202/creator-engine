# Dependency, License & Resource Audit (`docs/DEPENDENCY_REVIEW.md`)

**Retrieval & Verification Date:** 2026-12-21 (Step 04 — No new dependencies installed)  
**Authoritative Companions:** [`THIRD_PARTY_NOTICES.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/THIRD_PARTY_NOTICES.md), `SBOM_PYTHON.cdx.json`, `SBOM_NODE.cdx.json`, `SBOM_MEDIA_RUNTIME.cdx.json`

---

## 1. Existing Frontend & Desktop Dependencies (Verified in `package.json` / `apps/studio/package.json`)

| Package | Pinned / Installed | License | Purpose & Surface | Redistribution / Action |
| :--- | :--- | :--- | :--- | :--- |
| `react`, `react-dom` | `^18.3.1` | MIT | Core UI runtime (`studio`, `website`, `dashboard`) | Retain notice |
| `konva` | `^10.14.0` | MIT | Interactive 2D canvas stage (`KonvaSceneStage.tsx`) | Retain notice; MIT verified on `konvajs/konva` |
| `wavesurfer.js` | `^8.1.2` | BSD-3-Clause | Audio waveform & region trimming (`WaveSurferPanel.tsx`) | Retain copyright/license notice (`katspaugh/wavesurfer.js`) |
| `marked` | `^18.4.2` | MIT | Markdown preview in Writing Studio | Sanitize rendered HTML; retain notice |
| `@iconify/react` + `@iconify-json/lucide` | `^6.0.5` / `^1.2.168` | MIT / ISC | Vector icon rendering (`733.84 kB` chunk) | Curate subset in Step 28 to cut bundle size |
| `@lottiefiles/dotlottie-react` | `^0.22.4` | MIT | Local dotLottie motion playback | Local player only; label asset rights |
| `cmdk`, `react-resizable-panels`, `lucide-react` | `^1.1.1`, `^4.27.4`, `^1.93.0` | MIT / ISC | Command palette, 3-col dock, UI icons | Retain notices |
| `electron`, `electron-builder` | `^40.10.2`, `^26.18.0` | MIT | Windows desktop shell & NSIS packaging | Bundle `LICENSE.electron.txt` & `LICENSES.chromium.html` |

---

## 2. Existing Python & Media Runtime Dependencies

| Package / Binary | Version | License | Status & Redistribution Constraint |
| :--- | :--- | :--- | :--- |
| `fastapi`, `pydantic`, `sqlalchemy`, `aiosqlite`, `alembic`, `pyjwt` | `0.163.1` / `2.x` | MIT | Core API & isolated SQLite/PostgreSQL persistence |
| `uvicorn`, `starlette`, `httpx`, `numpy`, `scenedetect` | `0.54.0` / `0.7.3` | BSD-3-Clause | ASGI server, HTTP client, array math, scene detection |
| `cryptography`, `python-multipart` | `50.0.2`, `0.0.34` | Apache-2.0 / BSD-3-Clause | Fernet vault & Argon2id hashing |
| `opencv-python` | `5.1.0.95` | Apache-2.0 (includes LGPL-2.1 `opencv_videoio_ffmpeg`) | Retain `cv2/LICENSE-3RD-PARTY.txt` notice |
| `faster-whisper`, `ctranslate2`, `onnxruntime` | `1.2.1`, `4.9.0`, `1.32.0` | MIT (`ctranslate2` bundles vendor DLLs) | Vendor DLL EULAs (`cudnn64_9.dll`, `libiomp5md.dll`) flagged `NOASSERTION` for Step 28 review |
| `av` (PyAV) | `19.0.2` (commented out in `requirements.txt`) | BSD-3-Clause (wheel bundles GPL `libx264`/`libx265`) | Keep excluded from commercial builds or rebuild against LGPL FFmpeg |
| Host `ffmpeg.exe` | `N-128227-g4811625b5f` | **GPLv3** (`--enable-gpl --enable-version3`) | **Blocker for commercial bundling:** Desktop installer excludes it; Step 28-29 requires audited LGPL build (`--disable-gpl --disable-nonfree`) |

---

## 3. Evaluated Candidate OSS Libraries (Not Installed in Step 04)

| Candidate | Official Repo / Docs | License | Target Step | Evaluation Decision |
| :--- | :--- | :--- | :--- | :--- |
| `@xyflow/react` (React Flow) | `xyflow/xyflow` (`https://reactflow.dev/`) | **MIT** | Step 24 | Approved candidate for visual workflow DAG canvas; no Pro subscription required |
| `@tanstack/react-virtual` | `TanStack/virtual` | **MIT** | Step 08 / Step 28 | Approved candidate if asset/layer lists exceed ~200 items |
| `@radix-ui/react-dialog` / `primitives` | `radix-ui/primitives` | **MIT** | Step 05 / Step 07 | Optional accessible primitive patterns; prefer custom ATELIER tokens |

---

## 4. Stock, Font, Icon & AI Provider Licensing Summary

- **Bundled Clean-Room Stock (`stock_library.py`):** 19 items (6 PNG, 8 SVG, 5 WAV) — `Original Clean-Room CC0 (UniEraX)`, attribution-free, 100% offline.
- **Creative Elements (`creative_elements.py`) & Audio Library (`audio_library.py`):** 48 SVG/PNG elements + 13 WAV stems — `CC0-1.0`, 100% offline.
- **TypeVault (`font_library.py`):** 65 Google Fonts metadata families (`OFL-1.1` / `Apache-2.0` / `UFL`), 0 pre-downloaded weights; on-demand download preserves per-family license files.
- **External Providers:** Openverse/Iconify/dotLottie (keyless); Ollama (optional local); Gemini/Groq/OpenRouter/HuggingFace/ElevenLabs/Unsplash/Pixabay (key-gated, `NOT CONFIGURED`); Pexels (`DISABLED` by policy).
