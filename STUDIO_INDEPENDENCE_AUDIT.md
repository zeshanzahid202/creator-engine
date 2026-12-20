# Studio Independence & Interoperability Audit

**Audit Scope:** All 16 numbered studios + Project Launcher in `apps/studio` (`StudioTab` in `apps/studio/src/App.tsx`).  
**Evaluation Criteria:** Independent launch, project creation, file import, editing, saving/reopening, exporting, independent processing, cross-studio interoperability, and unnecessary coupling.

---

## 1. Studio Independence Matrix

| Studio | Independent Launch | Project Creation | File Import | Editing | Save & Reopen | Export | Independent Processing | Unnecessary Cross-Studio Coupling |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0. Project Launcher** (`overview`) | Yes | Yes (Workspace/Project) | Yes (`.ceproj` / `.json`) | Project metadata | Yes (SQLite + `.ceproj`) | Yes (`.ceproj` bundle) | Yes | None (Root orchestrator) |
| **1. Design Studio** (`design`) | Yes | Creates SceneDocument | SVG import, Raster trace, Asset insert | Konva 2D layers, text, shapes, reflow | Yes (`scene_documents` + revisions) | SVG, PNG, JPEG, PDF, ZIP | Yes (Python `creative_renderer`) | Soft coupling to `brands` (`activeBrandId` optional) |
| **2. Image Studio** (`images`) | Yes | Uses Workspace/Project | Upload PNG/JPG/WEBP | Crop, resize, rotate, flip, tone, 6 filters, 2x upscale, matte | Yes (`media_assets`) | PNG, JPEG, WEBP | Yes (OpenCV `image_studio.py`) | Optional "Insert to Scene" targets `Design Studio` |
| **3. Video Studio** (`video`) | Yes | Uses Workspace/Project | Upload video/audio/image | Multi-clip sequence, trim, xfade, speed, LUT, overlay | Partial (timeline not persisted as DB entity) | **Broken** (Multi-clip compose fails FFmpeg 2880417800) | Yes (FFmpeg CLI) | None required; optional audio/image mux |
| **4. AI Video Studio** (`video-gen`) | Yes | Uses Workspace | Prompt + optional source image | Prompt/aspect/duration/provider selection | In-memory job ledger only | Externally blocked (no keys/weights) | External / ComfyUI | None |
| **5. Audio Studio** (`audio`) | Yes | Uses Workspace/Project | Upload WAV/MP3/OGG + Mic capture | WaveSurfer region trim, gain, EQ, high-pass, fade, 6 presets, mix | Yes (`media_assets`) | WAV (processed/mixed) | Yes (`audio_processor.py` + FFmpeg) | None |
| **6. Writing Studio** (`writing`) | Yes | Uses Workspace/Project | Prompt / brief input | Markdown copy editing, brief & brand voice gen | Yes (`copy_documents`) | Copy text / Markdown | Yes (`provider_registry.py`) | Optional `brandVersionId` for tone |
| **7. Animation Studio** (`animation`) | Yes | Uses Workspace | **Depends on Design Studio** (`SceneDocument`) | Apply 9 motion presets to SceneGraph | Yes (`scene_documents`) | WebM VP9 (`animation_exporter.py`) | Yes | **Coupled to Design Studio:** Cannot animate standalone images/layers without an existing `SceneDocument` |
| **8. BrandDNA Studio** (`brands`) | Yes | Creates BrandKit & BrandDNAVersion | JSON / form / 12 industry presets | Palette, typography, lexical rules, WCAG contrast | Yes (`brand_kits` + `brand_dna_versions`) | BrandDNA JSON | Yes (`brand_dna.py`) | None (upstream provider to other studios) |
| **9. Campaign Factory** (`campaigns`) | Yes | Creates Campaign + Deliverables | Brief + BrandDNA + Template | Multi-channel deliverable generation | Yes (`campaigns` + `campaign_deliverables`) | ZIP bundle | Yes (`campaign/factory.py`) | Generates `SceneDocument`s & `CopyDocument`s; requires Project |
| **10. Asset Library** (`assets`) | Yes | Uses Workspace/Project | Local upload + Stock/External/Font import | Search, favorite, categorize, license manifest | Yes (`media_assets` + `storage/typevault`) | Download / Import | Yes | Acts as hub routing to Design, Video, or Audio |
| **11. Clipping Studio** (`clipping`) | Yes | Uses Workspace | Video asset selection | Transcript edit, candidate trim/approve/reject | Yes (`transcripts`, `clip_candidates`) | **Broken** batch export (calls `compose_video_timeline`) | Yes (Faster-Whisper + PySceneDetect) | Calls `video_composer.py` for batch slice export |
| **12. Publishing Studio** (`publishing`) | Yes | Uses Workspace/Project | Post caption/hashtags/media | Calendar scheduling & platform spec validation | Yes (`publishing_posts`) | **Externally blocked** (no OAuth) | Spec validation only | None |
| **13. Analytics Studio** (`analytics`) | Yes | Uses Workspace/Project | None (read-only telemetry) | Creative Genome synthesis trigger | Yes (`creative_genome_profiles`) | JSON telemetry | Yes (`creative_genome.py`) | Aggregates outputs from Projects, Scenes, Campaigns, Exports |
| **14. Automation Studio** (`workflows`) | Yes | Creates WorkflowDefinition / BatchRun | CSV upload for batch | DAG workflow & CSV batch execution/retry | Yes (`workflow_definitions`, `batch_runs`) | Batch ZIP / artifacts | Yes (`workflow_engine.py`, `batch_engine.py`) | Orchestrates Design/Brand/Campaign engines |
| **15. Review & Collab** (`reviews`) | Yes | Creates ReviewRequest | Target entity ID | Comments, approve/reject decisions | Yes (`review_requests`, `review_comments`) | Review status | Yes | References Scene/Project/Campaign IDs |
| **16. Providers & Vault** (`integrations`) | Yes | Global/Workspace Vault | API keys & runtime prefs | Key storage, model discovery, diagnostics, live probe | Yes (`storage/providers/vault.enc`) | Diagnostics JSON | Yes (`external_providers.py`) | None (upstream provider to Writing, Assistant, Assets, Audio) |

---

## 2. Key Architectural Findings on Studio Coupling

1. **Good Decoupling via Unified Shell (`App.tsx`):** Every studio is lazy-loaded via `React.lazy()` and receives `client: CreatorEngineClient` and `workspaceId` as props. Most studios (`Image`, `Audio`, `Writing`, `BrandDNA`, `Providers`, `Publishing`, `Asset Library`) can operate immediately without requiring another studio to be opened first.
2. **Unnecessary Coupling Identified:**
   - **Animation Studio → Design Studio:** `AnimationStudioPanel` operates exclusively on `SceneDocument` records created in `DesignCanvasStudio` (`POST /scenes/{id}/animate-export`). A user wanting to animate a standalone image or SVG in Animation Studio must first create a scene in Design Studio.
   - **Video Studio Timeline Persistence Gap:** Unlike Design Studio (`scene_documents`) or Writing Studio (`copy_documents`), `VideoStudioPanel` keeps its multi-clip sequence (`V1 SEQUENCE`) in local React state (`ProductionPanels.tsx`), meaning refreshing the browser loses the assembled timeline.
   - **Clipping Studio Batch Export → `video_composer.py`:** `clipping.py` delegates `batch_export_sliced_clips` to `compose_video_timeline`, so the FFmpeg `-filter_complex_script` bug in `video_composer.py` breaks Clipping Studio batch exports as well.
   - **Global `activeProjectId` Dependency:** Several studios (`Design`, `Campaigns`, `Writing`) expect an active project to exist; if a user lands on a fresh workspace with 0 projects, they must create a project in `Project Launcher` first before creating scenes or campaigns.
