# Creator Engine — Technical & Proprietary Engine Architecture (`docs/CREATIVE_ENGINE_ARCHITECTURE.md`)

**Product:** Creator Engine (Standalone Acquisition Asset)  
**Schema Baseline:** `SceneGraph v1.0.0` (`+` multi-page/locking/gradient/clipMask/crop extensions) · `BrandDNA v1.0.0` · Alembic `0003_workflow_batch_automation` (`39` SQLite/PostgreSQL tables)

---

## 1. Architectural Separation for Acquisition Transfer

```text
03-UniEraX-Creator-Engine/
├── apps/
│   ├── api/                 # FastAPI async REST API (Auth, RBAC, Workspaces, Brands, Scenes, Campaigns, Workflows, Batch, Audio, Media, Reviews)
│   ├── worker/              # Async subprocess worker (concurrency=1 safe for 8 GB hosts; FFmpeg probe/trim/reframe/export)
│   ├── studio/              # Clean-room Vite + React + TypeScript Unified Studio (9 lazy-loaded workspace tabs)
│   ├── dashboard/           # Route-split Creator Workbench UI (25 lazy chunks)
│   ├── website/             # Public landing marketing site
│   └── brand-studio/        # QUARANTINED Hatch-origin module (excluded from clean-room IP; tested in isolation)
├── packages/
│   ├── shared-contracts/    # Aspect presets, safe zones, white-label brand defaults
│   ├── scene-engine/        # TypeScript SceneGraph v1.0 validator, LayerStyle (Gradient/ClipMask), CropBox, Multi-Page contracts
│   ├── brand-engine/        # TypeScript BrandDNA v1.0 & WCAG contrast governance contracts
│   └── sdk/                 # CreatorEngineClient zero-dependency TypeScript SDK
├── engines/
│   ├── reflow/              # scene_graph.py + migrate_scene_schema() + scene_ops.py + reflow_solver.py
│   ├── quality/             # brand_dna.py + quality_gate.py (QG-01..QG-06 + apply_quality_auto_fixes())
│   ├── rendering/           # creative_renderer.py (SVG/PNG/JPEG/PDF/ZIP), audio_processor.py (fades + PCM waveform), video_composer.py
│   ├── campaign/            # factory.py, workflow_engine.py (7-step DAG), batch_engine.py (CSV/JSON bulk generator)
│   ├── intelligence/        # provider_registry.py (Deterministic, Ollama, OpenAI-compatible BYOK, Google Gemini REST)
│   └── clipping/            # PySceneDetect + faster-whisper transcript/scene segmentation + deduplication
└── database/alembic/        # Migrations 0001 -> 0002 -> 0003 (39 tables cleanly round-tripped)
```

---

## 2. Six Differentiating Proprietary Systems

1. **Universal `SceneGraph v1.0` & `scene_ops` (`engines/reflow/` & `packages/scene-engine/`):**
   - Canonical representation shared identically across Design Studio canvas, Cross-Format Reflow Solver, Campaign Factory, Workflow DAG, Batch Generator, and SVG/PNG/JPEG/PDF renderers.
   - Day 6 additions: `locked` layer protection during alignment, `group_layers` / `ungroup_layer` with cycle detection, `align_layers` (`left/center/right/top/middle/bottom/distribute`), `GradientSpec` fills, `clipMask` (`rounded` / `circle`), normalized `CropBox` ROIs, multi-page `pages[]`, `duplicate_scene()`, and `migrate_scene_schema()` (`0.9.0 -> 1.0.0`).
2. **Deterministic `BrandDNA v1.0` & `QualityGate` (`engines/quality/`):**
   - Strictly separates repeatable mechanical rules from advisory guidance.
   - Evaluates canvas bounds (`QG-02`), safe-zone intrusion (`QG-03`), text overflow (`QG-04`), foreground collisions (`QG-01`), WCAG 2.1 contrast (`QG-05`), and brand governance (`QG-06`: locked palette hexes, restricted words, max headline words, unsupported fonts, logo `minWidthPx`, logo `allowedCorners`, missing logo asset/wordmark) — with machine-readable `correction_suggestion` strings and `apply_quality_auto_fixes()`.
3. **7-Step Creative Production Workflow DAG (`engines/campaign/workflow_engine.py`):**
   - Persistent dependency graph (`brief_validation -> brand_dna_check -> copy_generation -> scene_composition -> cross_format_reflow -> quality_gate -> rendering_and_package`) backed by `workflow_runs`, supporting step timing telemetry, conditional render skipping, cancellation (`POST /workflows/{id}/cancel`), and step-level retry (`POST /workflows/{id}/retry`).
4. **CSV / JSON Batch Creative Automation (`engines/campaign/batch_engine.py`):**
   - Parses structured CSV/JSON rows, substitutes `{{variable}}` tokens across SceneGraph layers, enforces BrandDNA + QualityGate per variant, renders PNG + SVG deliverables with configurable naming conventions, exposes failed-item error diagnostics + per-item retry (`POST /batch/{id}/items/{item_id}/retry`), and seals a SHA-256 verified bulk ZIP archive.
5. **Deterministic Rendering, PCM Waveform & Video Timeline Composition (`engines/rendering/`):**
   - Single-process OpenCV + NumPy + pure-Python SVG 1.1 + PDF 1.4 (`%PDF-1.4`) + ZIP (`manifest.json`) generator with ROI-local compositing (`7.01 MB` traced peak).
   - Audio mastering (`afade` fade-in/out, highpass filter, loudness normalize, track `amix`, `extract_wav_waveform_peaks` PCM peak/dBFS envelope).
   - Video timeline composer (`compose_video_timeline`: multi-clip trim, `xfade`/`concat`, `16:9`/`9:16`/`1:1`/`4:5` reframe, RGBA OpenCV text badge overlay without fontconfig dependencies, WebM VP9/MP4 profile-governed export).
6. **Provider-Independent AI Registry (`engines/intelligence/provider_registry.py`):**
   - Supports `deterministic` (PKR 0 offline rule engine), local `ollama`, `byok` (OpenAI-compatible), and `gemini` (Google Generative Language REST with `x-goog-api-key` header, `429` retry, `PROMPT_VERSION="v1.1.0"`, and `UsageEvent` metering). Unconfigured keys fail explicitly (`HTTP 503`) unless `allow_deterministic_fallback=True` is explicitly requested and labeled `fallback_used=True`.
