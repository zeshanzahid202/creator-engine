# STEP 20 — Writing, Document, Presentation & Content Planning

**Status:** `REVIEW REQUIRED` (Awaiting founder `APPROVE STEP 21`)
**Date:** 2026-12-21
**Branch:** `dev/acquisition-mvp`

## 1. Summary of Changes
- **`apps/studio/src/components/ProductionPanels.tsx` (`WritingStudioPanel`)**:
  - Added live `wordCount` badge, `Dir: LTR` / `Dir: RTL` language direction toggle (`textDir` applied to both editor `<textarea>` and live sanitized preview), `Find & Replace All` bar (`findText`, `replaceText`), and persisted `Saved Manuscript Revisions` (`Save Rev`, `Compare`, `Restore` with word-count delta).
- **`tests/test_step20_writing_docs.py`**:
  - Created and reopened multiple `CopyDocument`s (`POST /api/v1/writing/generate`, `GET /api/v1/writing/`) including English and Urdu RTL copy (`"نیا تخلیقی انجن — Urdu RTL Launch Copy"`).
  - Verified live vs deterministic status (`POST /api/v1/writing/providers/test` reports `reachable: false` without keys; deterministic mode reports `generation_mode: "deterministic_rule_engine"`).
  - Created an original 3-slide `SceneGraph` deck (`add_page` x2) and validated exported multi-page `%PDF-1.4` and editable `.pptx` (`ppt/slides/slide*.xml`).

## 2. Verification Results
- **Pytest (`tests/test_step20_writing_docs.py`):** `1 passed in 23.91s` (`0` failed, `0` skipped).
- **TypeScript & Contract Checks:** `npm run typecheck:studio` passed with `0` errors; `node tests/test_ts_contracts.mjs` passed.
- **Production Build:** `npm run build:studio` succeeded in `36.11s`.
- **Live Playwright Edge QA (`6. Writing Studio` on isolated `8200` / `3200`):** Verified `Dir: RTL`, live word count, `Find & Replace All`, `Save Rev` / `Compare`, `Documents (1)` persistence, `0` console errors, `0` page errors, and `0` HTTP 5xx responses. Screenshot saved at `audit_evidence/step-20/step20-writing-studio.png`.
- **Database Checksums:** Unchanged since Step 16 (`apps/brand-studio/app.db`: `99FA2D4577C6ECFEBDAA7F76DF1B42F464BC61FC8E60968941AF00668EB92B5D`, `storage/unierax.db`: `B1B6EC5E69093E26C09DAA2F76D34D9750D74DF8393D43269201E0400088F069`).
