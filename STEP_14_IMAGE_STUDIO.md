# STEP 14 — Image Studio Non-Destructive Photo Editing

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 15`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`engines/enhancement/image_studio.py` & `apps/api/app/api/v1/endpoints/images.py`**:
  - Added `temperature` (`-100.0` to `+100.0`) warm/cool white-balance adjustment to `ImageProcessRequest` and `_apply_tone_and_color` while preserving alpha channels.
  - Added explicit `strip_metadata` field to `ImageProcessRequest` (OpenCV `imencode` strips EXIF/IPTC metadata cleanly).
- **`packages/sdk/src/index.ts`**:
  - Added `getImageMetadata(assetId)` to `CreatorEngineClient` for typed `/images/{assetId}/metadata` access.
- **`apps/studio/src/components/ImageAndAnimationPanel.tsx` (`ImageStudioPanel`)**:
  - Added `Temperature` slider, `Reset` button, and non-destructive `recipeUndo` / `recipeRedo` history wired into `WorkspaceHeaderBar`.
  - Added persistent per-asset recipe storage (`ce_image_recipe_${workspaceId}_${selectedAssetId}`) so reopening an image restores its non-destructive edit stack without altering the source asset.
  - Added `Before / After / Split` viewport comparison modes using authenticated `/media/{assetId}/stream` source preview alongside the processed output, plus a live `Histogram Mean Luma` / `RGB Avg` / `Alpha` / `Aspect` metadata bar.
- **`tests/test_step14_image_studio.py`**:
  - Tested corrupt image rejection, RGBA PNG upload, source SHA-256 preservation across repeated edits, non-destructive stack (`brightness`, `contrast`, `saturation`, `temperature`, `rotate_deg=90`, `flip`, `sharpen`, `upscale_2x`, `remove_background`), deterministic identical SHA-256 on reopen/reprocess, truthful `opencv_grabcut_heuristic` and `lanczos_2x_deterministic` labels, and decoded PNG/JPEG/WebP output validation.

## 2. Verification Results
- **Pytest (`tests/test_step14_image_studio.py`):** `1 passed in 9.59s` (`0` failed, `0` skipped).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded in `14.44s`.
- **Live Playwright Edge QA:** Verified `2. Image Studio` with real PNG upload, Sepia LUT export, `Split` Before/After view, Histogram metadata bar, `0` console errors, `0` page errors, and `0` HTTP 5xx responses. Screenshot saved at `audit_evidence/step-14/step14-image-before-after.png`.
- **Protected Databases:** `storage/unierax.db` (`425747F6DA5380AC1A3A943E6EEAA9D3C37A30D755A86D4C4C3196492ED25F26`) and `apps/brand-studio/app.db` (`99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`) verified unmodified.
