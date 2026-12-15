# Creator Engine — Engineering & Acquirer Handover Guide (`docs/BUYER_HANDOVER_GUIDE.md`)

**Target Release:** `v1.0.0-RC.1`  
**Audience:** Acquiring Engineering Lead, Principal Architect, DevSecOps & SRE Teams

---

## 1. Repository Map & Module Boundaries
- **`apps/studio/`**: Primary clean-room React 18 + TypeScript + Vite 6 application (`src/App.tsx`, `src/components/{DesignCanvasStudio,ProductionPanels,WorkflowAndBatchPanel}.tsx`). Consumes `@creator-engine/*` workspace packages exclusively.
- **`apps/api/`**: Async FastAPI application (`app/main.py`, `app/config/settings.py`, `app/core/{auth,database,dependencies,storage_security}.py`, `app/models/*`, `app/api/v1/endpoints/*`).
- **`apps/worker/`**: Single-process async job runner (`services/worker_service.py`, `handlers/*`) polled inside `app.main` lifespan or runnable standalone via `python -m apps.worker.main`.
- **`engines/`**: Pure Python creative automation modules (`reflow/`, `quality/`, `campaign/`, `rendering/`, `intelligence/`, `clipping/`, `audio_analysis/`, `scene_analysis/`).
- **`packages/`**: Shareable TypeScript workspace packages (`shared-contracts`, `scene-engine`, `brand-engine`, `sdk`).
- **`database/alembic/`**: Sequential schema revisions `0001_unified_core_baseline` -> `0002_creative_production` -> `0003_workflow_batch_automation` (`39` tables total).

---

## 2. Database Schemas, Migrations & Project Persistence
- **Local Default:** `sqlite+aiosqlite` with `PRAGMA foreign_keys=ON` (`apps/api/app/core/database.py`).
- **Production Scale:** Switch `DATABASE_URL` to `postgresql+asyncpg://...` and run `python -m alembic -c database/alembic/alembic.ini upgrade head`.
- **Key Domain Tables:**
  - Identity & RBAC: `profiles`, `workspaces`, `workspace_members`, `workspace_invitations`, `revoked_tokens`
  - Brand & Creative Core: `brand_kits`, `brand_dna_versions`, `scene_documents`, `scene_revisions`, `copy_documents`, `campaigns`, `campaign_deliverables`, `workflow_runs`, `batch_jobs`, `batch_items`, `review_requests`, `review_comments`
  - Media & Rendering: `projects`, `media_assets`, `processing_jobs`, `clips`, `exports`, `usage_events`

---

## 3. Core Lifecycles (Rendering, Workflow DAG, Batch & AI)
1. **Rendering Lifecycle (`creative_renderer.py`):** Accepts `SceneGraphV1` + optional `BrandDNAV1` + verified local `asset_paths`, validates schema, renders deterministic SVG 1.1 (`<defs>` gradients + `<clipPath>`), OpenCV BGR raster with ROI-local alpha blending -> PNG/JPEG + PDF 1.4 (`%PDF-1.4` JPEG stream) -> `build_creative_zip_package` with SHA-256 `manifest.json`.
2. **Workflow DAG Lifecycle (`workflow_engine.py`):** Evaluates topological `depends_on` edges (`brief_validation -> brand_dna_check -> copy_generation -> scene_composition -> cross_format_reflow -> quality_gate -> rendering_and_package`), writes `SceneDocument` + `Export` (`await db.flush()` before `WorkflowRun`), and supports step-level retry (`POST /workflows/{id}/retry`) & cancel.
3. **Batch Lifecycle (`batch_engine.py`):** Parses CSV/JSON -> substitutes `{{var}}` -> reflows + QualityGates each item -> exports per-item PNG/SVG + aggregate ZIP, with isolated single-row failure recovery (`POST /batch/{id}/items/{item_id}/retry`).
4. **AI Provider Interface (`provider_registry.py`):** Selects `deterministic`, `ollama`, `byok` (OpenAI-compatible), or `gemini` (Google Generative Language REST using `x-goog-api-key`). Zero hidden fallbacks unless `allow_deterministic_fallback=True` is explicitly set.

---

## 4. Extension Points & Independent Maintenance
- **Add a New Scene Layer Type or Export Format:** Extend `LayerType` in `engines/reflow/scene_graph.py` + `packages/scene-engine/src/index.ts`, then add renderer handling in `engines/rendering/creative_renderer.py`.
- **Add a Custom BrandDNA Rule:** Add deterministic check + `QualityViolation(..., correction_suggestion=...)` inside `engines/quality/quality_gate.py` (`QG-06`) and optional fixer logic in `apply_quality_auto_fixes()`.
- **Add a New AI Provider:** Add branch inside `engines/intelligence/provider_registry.py` (`get_ai_provider_status` + `generate_structured_copy`) preserving env-only secret lookup & `503` unconfigured behavior.
- **White-Label Rebranding:** Edit `DEFAULT_WHITE_LABEL_CONFIG` inside `packages/shared-contracts/src/index.ts` and rebuild `apps/studio`.

---

## 5. Security, Backup, Recovery & Known Technical Debt
- **Security Model:** Argon2id password hashing + JWT HS256/HS512 (`AUTH_ISSUER`, `AUTH_AUDIENCE`, `RevokedToken`), server-enforced workspace RBAC (`get_user_workspace_role`), `resolve_safe_storage_path()` traversal defense, magic-byte file verification, no `shell=True`.
- **Backup & Recovery:** Back up PostgreSQL/SQLite DB + `MEDIA_STORAGE_ROOT`; individual scenes also support portable `JSON Backup` / `Restore JSON` with strict schema validation.
- **Technical Debt to Address Post-Acquisition:**
  1. Offload synchronous `/batch/execute` and `/media/compose-timeline` loops to dedicated distributed queue workers (Celery/ARQ/Redis) for high-concurrency multi-tenant SaaS scale.
  2. Replace Host GPLv3 FFmpeg with buyer-audited LGPLv2.1+ FFmpeg binary (`CB-01`) and remove `apps/brand-studio/` completely if Hatch assignment isn't pursued.
  3. Install Playwright Chromium binaries in CI for automated headless DOM regression runs (`CB-07`).
