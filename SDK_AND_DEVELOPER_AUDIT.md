# SDK, API & Developer Platform Audit

**Audit Date:** 2026-12-20

---

## 1. REST API Inventory (`apps/api/app/api/v1/`)
- **Total FastAPI Endpoints:** **200** across **23** router modules, served under `/api/v1` with OpenAPI JSON at `/api/v1/openapi.json`.

| Router Module | Endpoints | Domain |
| :--- | ---: | :--- |
| `media_and_jobs.py` | 25 | Media library, background jobs, clips, exports, usage, notifications |
| `scenes.py` | 20 | SceneGraph CRUD, revisions, reflow, SVG/PNG/JPEG/PDF/ZIP export, SVG import, raster trace, video compose, audio waveform |
| `providers.py` | 18 | 13-provider registry, vault credentials, live model discovery, diagnostics, external asset search/import |
| `audio.py` | 13 | WAV mastering, multi-track mixing, local TTS, transcription, audio extraction |
| `clipping.py` | 13 | AI clipping pipeline, Ollama probe, transcripts, clip candidates, batch slice export |
| `library.py` | 13 | Unified asset management & license manifest |
| `fonts.py` | 12 | TypeVault 65-family font catalog, download, manifest, GitHub lookup, preferences |
| `projects.py` | 11 | Project CRUD, duplicate, archive/restore, settings, `.ceproj` bundle export/import |
| `writing.py` | 11 | Copy documents, AI provider config/test, creative briefs, brand voice |
| `publishing.py` | 7 | Social OAuth readiness, post CRUD, spec validation, live publish |
| `workspaces.py` | 7 | Workspaces, RBAC members, workspace settings |
| `images.py` | 6 | Image upload, OpenCV processing pipeline, insert into scene |
| `auth.py` | 5 | Register, login, me, logout, token handling |
| `brands.py` | 5 | BrandKit & BrandDNA v1.0 versions, content validation |
| `workflows.py` | 5 | Workflow DAG definitions, execution, retry, cancel |
| `batch.py` | 4 | CSV batch creative automation & item retry |
| `elements.py` | 4 | 48 clean-room creative elements catalog & SVG/PNG previews |
| `genome.py` | 4 | Creative Genome synthesis, analytics summary, AI Assistant |
| `video_gen.py` | 4 | AI video generation provider status, job queue & cancel |
| `campaigns.py` | 3 | 11-stage Campaign Factory & ZIP export |
| `health.py` | 3 | Health & diagnostics |
| `stock.py` | 3 | 19-item clean-room stock catalog, preview, workspace import |
| `reviews.py` | 4 | Review requests, comments, approve/reject decisions |

---

## 2. TypeScript SDK & Shared Packages (`packages/*`)
- **`@creator-engine/sdk` (`packages/sdk/src/index.ts`, 1,379 lines):**
  - **137 methods** on `CreatorEngineClient` covering auth, workspaces, projects, brands, scenes, writing, campaigns, media, audio, reviews, workflows, batch, images, animation, clipping, video-gen, analytics, publishing, assistant, stock, fonts, and external providers.
  - Passes `tsc --noEmit` cleanly (`0` errors) and includes `getSdkMetadata()`.
  - **Coverage Gap:** 137 SDK methods vs 200 REST endpoints (63 endpoints—mostly granular sub-routes, `elements.py`, `library.py`, `health` sub-routes, and `usage`/`notifications`—are not wrapped in `CreatorEngineClient`).
- **`@creator-engine/shared-contracts` (`packages/shared-contracts/src/index.ts`, 248 lines):** Aspect ratio presets, `PLATFORM_SAFE_ZONES` (15 presets), `PRESET_DIMENSIONS`, `ADAPTIVE_FORMAT_PROFILES`, white-label config. Passes `tsc --noEmit`.
- **`@creator-engine/scene-engine` (`packages/scene-engine/`, 692 lines):** `SceneGraph v1.0` schema, validator, gradients, masks, multi-page contracts, OpenReel snapping/timeline helpers. Passes `tsc --noEmit`.
- **`@creator-engine/brand-engine` (`packages/brand-engine/`, 217 lines):** `BrandDNA v1.0` rules & WCAG 2.1 contrast helpers. Passes `tsc --noEmit`.
- **`engines/shared_contracts/` (181 lines):** Python mirror of `ADAPTIVE_FORMAT_PROFILES` & aspect presets.

---

## 3. Missing Developer Platform Capabilities
| Capability | Status | Details |
| :--- | :--- | :--- |
| **Python SDK** | **Missing** | No installable Python client package (`pip` package) wrapping `/api/v1`; Python consumers import `engines/*` directly |
| **CLI Tool** | **Missing** | No `creator-engine` CLI binary/entrypoint (`scripts/` contains ad-hoc helper scripts only) |
| **Webhooks System** | **Missing** | No outbound webhook registration, signing, or event delivery for job/export/review completion |
| **Plugin / Extension API** | **Missing** | No third-party plugin loader or sandboxed extension manifest |
| **Headless Python Engines** | **Available** | `engines/*` (16 modules, 25,606 LOC) can be imported and executed headlessly without FastAPI |
| **Developer Documentation** | **Available** | `docs/API-REFERENCE.md`, `docs/ENGINE-INTEGRATION.md`, `docs/PROCESSING-API.md`, `CREATOR_ENGINE_SCENEGRAPH_V1_SPECIFICATION.md`, `CREATOR_ENGINE_BRANDDNA_V1_SPECIFICATION.md` |
