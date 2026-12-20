# Remaining Work & Blockers Register

**Audit Date:** 2026-12-20

---

## P0 — Critical Functional & Build Blockers (Must Fix Before Release)

1. **Multi-Clip Video Composition Broken (`engines/rendering/video_composer.py:495`)**
   - **Impact:** Breaks `3. Video Studio` timeline export, `11. Clipping Studio` batch clip export, `create_acquisition_demo.py`, and 5 pytest E2E tests.
   - **Root Cause:** Passes `-filter_complex_script` which fails with FFmpeg exit code `2880417800` on FFmpeg `N-128227` (2026 build).
   - **Fix:** Replace `-filter_complex_script` with `-/filter_complex` (or inline `-filter_complex` where length permits) and re-run all 5 failing video tests.

2. **`apps/studio` TypeScript Compilation Failure (`npm run typecheck:studio`)**
   - **Impact:** 4 `tsc --noEmit` errors in `ExternalDiscoveryPanel.tsx` (`Icon` not found) and `KonvaSceneStage.tsx` (`Props.client`, implicit `any` `blob`, `LayerContent.fit`).
   - **Fix:** Import `Icon` from `@iconify/react`, add `client` & `fit` to interfaces, type `blob: Blob`.

3. **Asset Library Blank Stock Preview Thumbnails (`10. Asset Library`)**
   - **Impact:** Live Playwright audit showed blank dark preview boxes for stock PNGs/SVGs and 2 HTTP 404 console errors.
   - **Fix:** Verify `getStockPreviewUrl` base URL resolution (`API_BASE` vs relative `/api/v1`) and authenticated/public preview serving.

---

## P1 — High-Priority Quality, Testing & Licensing Debt

4. **Pytest Suite Drift (`tests/test_stock_and_presets.py` & `tests/test_phase4_ai.py`)**
   - `test_stock_catalog_materialization` and `test_stock_api_list_preview_and_workspace_import` assert `14` items while `STOCK_CATALOG` now has `19`.
   - `test_phase4_ai_pipeline` fails 1/23 checks on synthetic demo transcript labeling.

5. **AI Assistant Copilot Locked to Deterministic Mode (`AssistantDrawer.tsx`)**
   - `AssistantDrawer.tsx` omits `use_live_ai`, `studio_context`, and `messages` when calling `client.askAssistant()`. Even with configured AI keys, the drawer never invokes live LLMs.

6. **GPLv3 FFmpeg Binary vs LGPL Distribution Policy**
   - Host FFmpeg is compiled with `--enable-gpl --enable-version3`, conflicting with `DEPLOYMENT.md` LGPL policy for commercial/proprietary distribution.

7. **Providers & Vault UI Status Labels (`ProviderControlPanel.tsx`)**
   - Summary cards linger on `... Loading provider registry...` and unconfigured cloud providers display `OFFLINE` instead of `NOT CONFIGURED`.

8. **Marketing Website & Legacy Dashboard Copy Drift**
   - `apps/website` states `"15 Creative Studios"` and `"v1.1.0-RC.4"` (actual: 16 numbered studios, desktop `v1.1.0-RC.3`).
   - `apps/dashboard` auth modal still mentions `"Supabase Multi-Tenant Auth"`.

---

## P2 — External Blockers & Strategic Product Gaps

9. **Unconfigured External Credentials (9/13 Providers + 5 Social OAuths)**
   - Gemini, Groq, OpenRouter, Hugging Face, ElevenLabs, Unsplash, Pixabay, ComfyUI/Veo/Runway, and YouTube/Meta/LinkedIn/TikTok OAuth all require user/operator credentials. Pexels remains policy-locked.

10. **Studio Independence & Persistence Gaps**
    - Persist `VideoStudioPanel` multi-clip timeline in SQLite (`timelines` table).
    - Decouple `AnimationStudioPanel` from requiring an existing `SceneDocument`.

11. **Developer Platform Gaps**
    - Wrap remaining 63 REST endpoints in `@creator-engine/sdk`, add Python SDK, CLI tool, and outbound webhooks.

12. **Repository Hygiene**
    - 96 uncommitted changes on `dev/acquisition-mvp`, no git remote configured, and `apps/brand-studio` (`5,626` LOC) still present in workspace tree.
