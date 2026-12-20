# Testing, Build & Distribution Report

**Audit Date:** 2026-12-20  
**Isolation Guarantee:** All tests executed against temporary isolated SQLite databases (`tests/conftest.py`); `storage/unierax.db` was never modified.

---

## 1. Automated Test Results

### 1.1 Python Test Suite (`python -m pytest -q --tb=short`)
- **Result:** **74 passed, 8 failed, 1 skipped** in `257.72s` (4m 17s).
- **Failures Breakdown:**
  1. **5 failures caused by `video_composer.py:495` (`FFmpegExecutionError: Command failed with exit code 2880417800`):**
     - `tests/test_day6_engines_and_workflows.py::test_end_to_end_day6_apis_workflow_batch_audio_video_isolation` (HTTP 422 on compose)
     - `tests/test_day6_engines_and_workflows.py::test_acquisition_demo_script_builds_isolated_package`
     - `tests/test_day7_release_candidate.py::test_scenarios_abcd_end_to_end_rc1`
     - `tests/test_oss_integrations.py::test_multiclip_timeline_compose_speed_and_transition`
     - `tests/test_rc2_studios_and_infra.py::test_rc2_full_api_image_animation_clipping_analytics_publishing_and_ai` (`batch_export_sliced_clips`)
     - *Root Cause:* `engines/rendering/video_composer.py` passes `-filter_complex_script` to FFmpeg `N-128227` (2026 build), which fails with exit code `2880417800`.
  2. **2 failures caused by `STOCK_CATALOG` count drift (`19` actual vs `14` expected):**
     - `tests/test_stock_and_presets.py::test_stock_catalog_materialization` (`assert 19 == 14`)
     - `tests/test_stock_and_presets.py::test_stock_api_list_preview_and_workspace_import` (`assert 19 == 14`)
  3. **1 failure in Phase 4 AI (`tests/test_phase4_ai.py::test_phase4_ai_pipeline`):**
     - 22 assertions passed (including real Faster-Whisper transcription & PySceneDetect); 1 assertion failed: `[FAIL] Explicit demo transcript is clearly labeled synthetic`.

### 1.2 Structural & Contract Verification
- **`node scripts/test-runner.js`:** **93 passed, 0 failed** (with 1 `[WARN]` because `localhost:8000` was not running during static check).
- **`node tests/test_ts_contracts.mjs`:** **Passed** (`SceneGraph v1.0, BrandDNA v1.0 & OpenReel Snapping/Timeline`).

---

## 2. TypeScript Checks & Production Builds

### 2.1 TypeScript (`tsc --noEmit`)
- **`npm run typecheck:studio`:** **FAILED** in `apps/studio` with **4 TypeScript errors**:
  - `src/components/ExternalDiscoveryPanel.tsx(186,20): error TS2304: Cannot find name 'Icon'.`
  - `src/components/KonvaSceneStage.tsx(56,3): error TS2339: Property 'client' does not exist on type 'Props'.`
  - `src/components/KonvaSceneStage.tsx(428,22): error TS7006: Parameter 'blob' implicitly has an 'any' type.`
  - `src/components/KonvaSceneStage.tsx(478,40): error TS2339: Property 'fit' does not exist on type 'LayerContent'.`
- **Workspace Packages:** `packages/shared-contracts`, `packages/scene-engine`, `packages/brand-engine`, and `packages/sdk` all **PASSED** `tsc --noEmit` with 0 errors.

### 2.2 Vite Production Builds (`npm run build:*`)
- `npm run build:studio`: **Passed** in `38.38s` (2,419 modules; 1 chunk >500 kB warning: `iconify-lucide-data` 733.84 kB).
- `npm run build:dashboard`: **Passed** in `27.36s` (2,046 modules).
- `npm run build:website`: **Passed** in `18.55s` (1,610 modules).

---

## 3. Media Rendering, Exports, Offline Mode & Windows Installer
- **Verified Working Exports:** SVG, PNG, JPEG, PDF, ZIP (`creative_renderer.py`), processed WAV (`audio_processor.py`), WebM VP9 animation (`animation_exporter.py`), single-clip MP4 trim/reframe (`storage/exports/`).
- **Broken Exports:** Multi-clip composed MP4/WebM (`video_composer.py`) and Clipping batch slice export.
- **Offline Functionality:** Deterministic Creative Core (SceneGraph, BrandDNA, Image Studio, Audio Studio, Animation Studio, 19 Stock items, 48 Elements, 13 Audio stems, Iconify Lucide icons) works 100% offline. TypeVault fonts (0 downloaded) and live AI/stock search require internet or local Ollama.
- **Windows Installer (`dist_rc/desktop-win/`):** `Creator Engine-v1.1.0-RC.3-win-x64.exe` (`103,346,844 B`) and `win-unpacked/` exist (built `12/17/2026`). Sidecar architecture requires host `python` and `ffmpeg` on PATH.
