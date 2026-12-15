# Architecture & Core Technical Differentiators

See [`docs/CREATIVE_ENGINE_ARCHITECTURE.md`](../../docs/CREATIVE_ENGINE_ARCHITECTURE.md) and [`docs/BUYER_HANDOVER_GUIDE.md`](../../docs/BUYER_HANDOVER_GUIDE.md) for the complete architecture, API route map (`apps/api/app/api/v1/`), 39-table Alembic schema (`0001..0003`), and clean-room TypeScript SDK (`@creator-engine/*`).

## Verified Core Engines (Original UniEraX Engineering)

| Engine | Implementation Files | Differentiator | Verified Limitations |
| :--- | :--- | :--- | :--- |
| **SceneGraph v1.0 & SceneOps** | `engines/reflow/scene_graph.py`, `scene_ops.py`, `reflow_solver.py`, `packages/scene-engine/src/index.ts` | Unified JSON scene graph shared across UI canvas, 5-stage deterministic cross-format reflow, locking, groups, multi-page, gradients/clipMasks/crops, and SVG/PNG/JPEG/PDF renderers | Text wrapping uses metric estimation (`0.54 * fontSize`) rather than system font-shaping engines (HarfBuzz/Canvas) for headless portability |
| **BrandDNA v1.0 & QualityGate** | `engines/quality/brand_dna.py`, `quality_gate.py`, `packages/brand-engine/src/index.ts` | Separates deterministic rules (`palette`, `typography`, `logoGovernance`, `lexicalRules`, `minContrast`) from advisory AI hints; generates actionable `correction_suggestion`s and 1-click deterministic repairs | Raster contrast checks evaluate canvas background fill rather than arbitrary hero photo luminance sampling |
| **Workflow DAG & Batch Engine** | `engines/campaign/workflow_engine.py`, `batch_engine.py`, `apps/api/app/api/v1/endpoints/{workflows,batch}.py` | Persistent 7-step DAG with step-level failure retry/cancel + CSV/JSON `{{variable}}` template batch renderer with per-item retry & SHA-256 ZIP manifests | FastAPI batch loop executes sequentially (`concurrency=1`, max 100 rows) to respect 8 GB workstation bounds |
| **Creative & Media Rendering** | `engines/rendering/creative_renderer.py`, `audio/audio_processor.py`, `video_composer.py` | Pure Python/OpenCV SVG/PNG/JPEG/PDF + `afade`/PCM waveform envelope + multi-clip `xfade`/RGBA overlay/Opus-audio WebM composition obeying `FFMPEG_PATH` & codec policy | Complex video timeline runs synchronously via FFmpeg CLI; production scale should dispatch through Celery/Redis workers |
