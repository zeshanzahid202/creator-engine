# Creator Engine — Intellectual Property Register (`docs/INTELLECTUAL_PROPERTY_REGISTER.md`)

**Maintained For:** Strategic IP Acquisition Due Diligence (`v1.0.0-RC.1`)  
**Principle:** Explicitly separates original UniEraX engineering from open-source dependencies, Hatch-quarantined legacy modules, and pending legal review items.

---

## Component Classification Register

| Component / Path | Origin / Author | Version | License | Copyright / Legal Owner | Redistribution / Transfer Notes | Commercial Classification |
| :--- | :--- | :---: | :--- | :--- | :--- | :---: |
| **`apps/studio/`** | Original clean-room code authored Days 4–7 | `1.0.0` | Proprietary | UniEraX / Founder *(pending deed)* | Rebrandable white-label UI (`DEFAULT_WHITE_LABEL_CONFIG`); `0` `@hatch` refs | **Proprietary UniEraX IP** *(pending formal assignment deed)* |
| **`packages/{shared-contracts,scene-engine,brand-engine,sdk}/`** | Original clean-room TypeScript SDK & schemas | `1.0.0` | Proprietary | UniEraX / Founder *(pending deed)* | Zero third-party code copied; matches Python contracts | **Proprietary UniEraX IP** |
| **`engines/{reflow,quality,campaign,intelligence,rendering}/`** | Original Python engines (`SceneGraph`, `BrandDNA`, `QualityGate`, `WorkflowDAG`, `BatchEngine`, `CreativeRenderer`, `VideoComposer`, `AudioProcessor`, `ProviderRegistry`) | `1.0.0-RC.1` | Proprietary | UniEraX / Founder *(pending deed)* | Subprocess invocation of FFmpeg CLI + permissive `cv2`/`numpy`/`pydantic` imports | **Proprietary UniEraX IP** |
| **`apps/api/` & `apps/worker/` & `database/alembic/`** | UniEraX FastAPI, Argon2id auth, RBAC, 39-table Alembic schema | `1.0.0-RC.1` | Proprietary | UniEraX / Founder *(pending deed)* | Independent async backend; zero UniEraX parent dependencies | **Proprietary UniEraX IP** |
| **`apps/dashboard/` & `apps/website/`** | UniEraX Phase 01 UI apps + Tailwind/Lucide/Recharts | `1.0.0` | Proprietary app code / MIT deps | UniEraX / OSS Authors | Route-split cleanly in Day 6 | **Proprietary UniEraX IP** + OSS |
| **Vite, React 18, TypeScript, Lucide-React, Recharts** | npm ecosystem (`SBOM_NODE.cdx.json`) | Pinned in lockfile | MIT / ISC / BSD | Upstream OSS Maintainers | Standard MIT/ISC copyright notices preserved (`THIRD_PARTY_NOTICES.md`) | **Permissively Licensed OSS** |
| **`jszip` (Dashboard legacy dep)** | npm ecosystem | `3.10.1` | Dual MIT OR GPLv3 | Stuart Knightley | MIT license elected in `THIRD_PARTY_NOTICES.md` | **Permissively Licensed OSS** |
| **FastAPI, SQLAlchemy, Pydantic, Alembic, httpx, numpy, faster-whisper, scenedetect** | PyPI (`SBOM_PYTHON.cdx.json`) | Audited Day 4 | MIT / BSD-3 / Apache-2.0 / PSF | Upstream Python Authors | Permissive OSS notices preserved; CTranslate2 runtime DLLs flagged separately | **Permissively Licensed OSS** |
| **`PyAV (av)`, `opencv-python` videoio DLL** | PyPI wheels (`SBOM_MEDIA_RUNTIME.cdx.json`) | `19.0.2` / `5.1.0` | BSD-3 (`av`) / Apache-2.0 (`cv2`) wrapping LGPL/GPL FFmpeg libs | Upstream Authors | Bundled FFmpeg DLLs inside wheels require counsel verification (`CB-03`) | **Pending Legal Review** |
| **Host `ffmpeg.exe` & `ffprobe.exe` (`BtbN.FFmpeg.GPL`)** | External WinGet package | `N-128227` | GPL-3.0-or-later | FFmpeg Developers | **NOT bundled in RC zip.** Must swap to LGPLv2.1+ build for redistribution (`CB-01`) | **Restricted Components** *(excluded)* |
| **`apps/brand-studio/` (`@hatch/space-sdk`, `app.db*`)** | Hatch recovery codebase | Legacy | Unverified Hatch ToS | Hatch / Mixed provenance | Strictly quarantined & **excluded** from `creator-engine-v1.0.0-RC.1.zip` & `SBOM_RELEASE_RC1` (`CB-04`) | **Restricted Components** *(excluded)* |
| **H.264 / HEVC / AAC Patent Stack (`libx264`, `libopenh264`)** | Codec standards | N/A | Patent / GPL / Cisco OpenH264 | MPEG-LA / Cisco / Maintainers | Default commercial config uses royalty-free WebM VP9 + Opus (`CB-02`) | **Pending Legal Review** |
