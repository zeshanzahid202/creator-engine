# STEP 02 — Critical Functional Regressions & Build Stabilization Report

**Step:** 02 — Stabilize critical functional regressions and build  
**Status:** `REVIEW REQUIRED` (awaiting founder `APPROVE STEP 03`)  
**Previous Approval:** Founder `APPROVE STEP 02` (2026-12-21)  
**Branch / HEAD:** `dev/acquisition-mvp` @ `4e9c4bf217bde8775f6b34d4ee0a61736cfded05`  
**Expenditure:** PKR 0  

---

## 1. Stabilized Regressions & Verification Scope

All P0 regressions identified in the baseline audit were resolved on `4e9c4bf` and re-verified in Step 02:

1. **FFmpeg Multi-Clip Composition (`engines/rendering/video_composer.py`):**
   - Replaced deprecated `-filter_complex_script` with inline `-filter_complex` (`< 4096` chars) and `-/filter_complex` (`>= 4096` chars) for FFmpeg `N-128227`.
   - Restricted dimension downscaling to `quality_preset="preview"` so default `9:16` exports produce `720x1280`.
   - **Step 02 Edge-Case Test:** Executed `compose_video_timeline` with spaces in directory/filenames (`folder with spaces/clip one 16x9.webm` + `clip two 4x3.webm` + `audio bed.wav`), mixed aspect ratios (`16:9` + `4:3` → `9:16`), `fade` xfade transition, `cobalt_studio` color grading, and text overlay. Verified via `ffprobe`: `vp9` (`720x1280`) + `opus`, `1.508s`, `85,531` bytes ([`step02_mixed_spaces_9x16.webm`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/step-02/step02_mixed_spaces_9x16.webm)).
2. **TypeScript Compilation & `objectURL` Lifecycle:**
   - `ExternalDiscoveryPanel.tsx` (`Icon` import), `KonvaSceneStage.tsx` (`client` prop, `Blob` typing, `URL.revokeObjectURL` cleanup at line 93), and `LayerContent.fit` in `packages/scene-engine/src/index.ts` & `engines/reflow/scene_graph.py`.
   - `npm run typecheck:studio` passes with **0 errors** across `apps/studio` and all 4 workspace packages.
3. **Asset Library Stock Previews (`UnifiedAssetLibraryPanel.tsx`):**
   - SVG `objectFit: "contain"` + padding, `var(--ce-elevated)` backdrop for dark/light themes, eager thumbnail loading for paginated items, and `onError` fallback.
   - Live Edge Playwright QA verified nonblank dark/light previews, project import, and 0 HTTP 404s.
4. **Stock Catalog, Synthetic Transcripts & Font Routes:**
   - `STOCK_CATALOG` validated at 19 clean-room CC0 items (6 PNG, 8 SVG, 5 WAV); `tests/test_stock_and_presets.py` updated cleanly.
   - `tests/test_phase4_ai.py` verifies `DeterministicFallbackProvider(..., explicit_demo=True)` is labeled `is_synthetic_demo: True` without mislabeling genuine Faster-Whisper transcripts.
   - `tests/test_font_library.py` passed **6/6** (variable font filenames, RTL, auth enforcement on mutating font routes).

---

## 2. Before / After Test & Build Comparison

| Check | Pre-Stabilization Baseline | Post-Stabilization (`4e9c4bf` + Step 02) | Status |
| :--- | :--- | :--- | :--- |
| `python -m pytest -v --tb=short` | 74 passed, **8 failed**, 1 skipped | **82 passed, 0 failed, 1 skipped** | PASS |
| `python -m pytest tests/test_font_library.py -v` | — | **6 passed, 0 failed** | PASS |
| `npm run typecheck:studio` | **4 TS errors** | **0 errors** (5 workspaces) | PASS |
| `node scripts/test-runner.js` | 93 passed, 0 failed | **93 passed, 0 failed** (1 `[WARN]` `:8000` offline) | PASS |
| `node tests/test_ts_contracts.mjs` | Passed | **Passed** | PASS |
| `npm run build:studio` / `website` / `dashboard` | Passed | **All 3 Passed** | PASS |

---

## 3. Protected Data, Security & Licensing

- **Protected DB SHA-256 Checksums (verified unchanged):**
  - `storage/unierax.db`: `425747F6DA5380AC1A3A943E6EEAA9D3C37A30D755A86D4C4C3196492ED25F26`
  - `apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`
- **Remaining External/Legal Blockers (carried to Steps 10/19/25/28):** Host FFmpeg GPLv3 & PyAV `libx264`/`libx265` DLLs vs commercial redistribution policy; unconfigured external AI/media/OAuth credentials.
