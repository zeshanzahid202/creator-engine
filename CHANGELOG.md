# Changelog (`CHANGELOG.md`)

All notable engineering milestones leading to **Creator Engine v1.0.0-RC.1** (Internal Release Candidate).

## `[1.0.0-RC.1]` — 2026-12-15 (Day 7: Release Candidate & Acquisition Handover)
### Added
- **Video Timeline Audio Muxing (`video_composer.py`, `media_and_jobs.py`, `ProductionPanels.tsx`):** Optional background/voice audio track mapping (`audio_asset_id`, `audio_volume`, `-shortest`) + UI pickers for Overlay Image & Audio Track in Video Timeline Studio.
- **Scene Backup & Restore (`DesignCanvasStudio.tsx`):** `Restore JSON` validated `.scene.json` import alongside existing `JSON Backup` export.
- **Standalone Setup & Operations Suite:** Updated `.env.example`, `README.md`, authored `INSTALLATION.md`, `DEPLOYMENT.md`, `TROUBLESHOOTING.md`, `scripts/start-local.ps1`, and `scripts/start-local.sh`.
- **Clean-Room Release Builder & BOM (`scripts/build_release_rc.py`):** Produces `SBOM_RELEASE_RC1.cdx.json` (`358` clean-room components, excluding quarantined `apps/brand-studio/`), `RELEASE_MANIFEST_v1.0.0-RC.1.json`, and internal verification archive `dist_rc/creator-engine-v1.0.0-RC.1.zip`.
- **Acquisition Data Room (`acquisition/01..11/`, `acquisition/README.md`) & Final Audit Reports:** Verified Scenarios A–D, 10-run consecutive workflow soak test, clean-install offline archive build, and live browser QA.

### Security & Hardening
- Changed `package.json` `dev:api` & `.env.example` `API_HOST` default to localhost (`127.0.0.1`).
- Added safe origin-matched CORS headers to `RequestValidationError` & global HTTP `500` exception handlers in `apps/api/app/main.py`.

## `[0.6.0-dev]` — 2026-12-14 (Day 6: Workflow DAG, Batch Automation & Performance)
- Added 7-step persistent Workflow DAG (`/api/v1/workflows`), CSV/JSON Batch Generator (`/api/v1/batch`), Alembic migration `0003_workflow_batch_automation` (`39` tables total).
- Extended `SceneGraph v1.0` & `scene_ops.py` (`locked`, `group/ungroup`, `align`, multi-page `pages[]`, gradients, `clipMask`, normalized `crop`, `migrate_scene_schema`).
- Added font/corner/asset QualityGate governance + 1-click `apply_quality_auto_fixes()`.
- Added pure NumPy PCM audio waveform (`GET /api/v1/audio/waveform/{id}`), `afade` fade-in/out, multi-clip `compose_video_timeline`, Google Gemini REST adapter, `Ctrl+K` Command Palette, and `React.lazy` bundle splitting (`-67.7%` dashboard entry JS, `-30.6%` render peak memory).

## `[0.5.0-dev]` — 2026-12-14 (Day 5: Functional Pipeline & Clean-Room Studio)
- Implemented `apps/studio` clean-room UI, `/brands`, `/scenes`, `/writing`, `/campaigns`, `/audio`, `/reviews`, deterministic SVG/PNG/JPEG/PDF/ZIP renderers, and Alembic `0002_creative_production`.

## `[0.1.0–0.4.0]` — Days 1–4 (Foundation, Recovery, Security Remediation & Contracts)
- Baseline inventory & verified DB backups (`aa68e00`), Hatch boundary isolation, Argon2id + JWT + multi-tenant RBAC remediation, configurable FFmpeg runtime, `SceneGraph v1.0` & `BrandDNA v1.0` contracts, and CycloneDX SBOMs.
