# CREATOR ENGINE — REVERSIBLE QUARANTINE & MOCK ISOLATION MANIFEST (DAY 2)

**Date:** December 7, 2026  
**Quarantine Policy:** Zero permanent deletions. All moved source files are relocated via `git mv` into `_quarantine/` preserving original directory layout for single-command rollback. Mock Dashboard UI studios are kept intact in Day 2 and inventoried below for Week 2 architectural consolidation.

---

## 1. Files Moved to Reversible Quarantine (`_quarantine/phase01_api/`)

Cross-repository import scans confirmed zero active imports in `apps/api/app/`, `apps/worker/`, `tests/`, or `scripts/test-runner.js` reference these Phase 01 scaffolding files (`apps/api/core/config.py` declared `VERSION = "1.0.0-phase1"` and `apps/api/api/v1/endpoints/projects.py` held hardcoded Unsplash mock project data).

| # | Original Path | Quarantined Path | Reason for Quarantine | Reference Check Result |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `apps/api/main.py` | `_quarantine/phase01_api/apps/api/main.py` | Redundant Phase 01 shim wrapper (`app.main` is authoritative entrypoint) | `0` runtime imports; only docs referenced it. |
| 2 | `apps/api/api/v1/router.py` | `_quarantine/phase01_api/apps/api/api/v1/router.py` | Obsolete Phase 01 router superseded by `apps/api/app/api/v1/router.py` | `0` runtime imports. |
| 3 | `apps/api/api/v1/endpoints/clipping.py` | `_quarantine/phase01_api/apps/api/api/v1/endpoints/clipping.py` | Obsolete Phase 01 stub | `0` runtime imports. |
| 4 | `apps/api/api/v1/endpoints/health.py` | `_quarantine/phase01_api/apps/api/api/v1/endpoints/health.py` | Obsolete Phase 01 health endpoint using `core.config` | `0` runtime imports. |
| 5 | `apps/api/api/v1/endpoints/projects.py` | `_quarantine/phase01_api/apps/api/api/v1/endpoints/projects.py` | Phase 01 `MOCK_PROJECTS` list containing external `images.unsplash.com` URLs | `0` runtime imports. |
| 6 | `apps/api/core/config.py` | `_quarantine/phase01_api/apps/api/core/config.py` | Obsolete `1.0.0-phase1` settings superseded by `app/config/settings.py` | Imported only by quarantined `api/v1/endpoints/health.py`. |
| 7 | `apps/api/core/logging.py` | `_quarantine/phase01_api/apps/api/core/logging.py` | Obsolete Phase 01 logger superseded by `app/core/logging.py` | `0` runtime imports. |

### Rollback Procedure
Every quarantined file can be restored to its exact pre-Day-2 location with `git mv _quarantine/phase01_api/<original_path> <original_path>` (or by reverting the Day 2 quarantine commit).

---

## 2. Preserved Directories Required by Existing Verification Harness

Empty scaffold directories asserted by `scripts/test-runner.js` (`engines/captions`, `engines/enhancement`, `engines/reframing`, `packages/ui`, `packages/shared`, `research/repositories`, `storage/*`) were **preserved untouched** so existing verification checks (`93/93`) continue to pass.

Unused empty subdirectories observed inside `apps/api/` (`app/modules/*`, `app/repositories`, `app/services`, `app/utils`, `migrations`, `schemas`, `services`) and `apps/dashboard/src/data` remain empty and benign pending backend service consolidation.

---

## 3. Mock Dashboard Studios Inventory (Kept Intact in Day 2)

Empirical scan of `apps/dashboard/src/pages/*.jsx` verified **5 API-backed pages** (`ClippingStudio.jsx`, `DashboardOverview.jsx`, `MediaLibrary.jsx`, `Projects.jsx`, `VideoEditor.jsx`) vs. **10 UI-only mock studio pages** containing zero `apiClient` / `fetch(` calls. Per Day 2 rules, all 10 remain untouched and are listed here for future feature/isolation decisions:

| # | Dashboard Studio File | Size (Bytes) | API Calls (`apiClient` / `fetch`) | Day 2 Disposition |
| :-: | :--- | :---: | :---: | :--- |
| 1 | `apps/dashboard/src/pages/AgencySuite.jsx` | `9,519` | None (`False`) | Intact — slated for mock UI isolation/replacement |
| 2 | `apps/dashboard/src/pages/AIWritingStudio.jsx` | `7,789` | None (`False`) | Intact — superseded by Brand Studio Writing Studio / future engine |
| 3 | `apps/dashboard/src/pages/CaptionStudio.jsx` | `8,542` | None (`False`) | Intact — UI shell pending real `engines/captions` |
| 4 | `apps/dashboard/src/pages/ColorGradingStudio.jsx` | `6,167` | None (`False`) | Intact — UI mock only |
| 5 | `apps/dashboard/src/pages/ContentPlanner.jsx` | `7,165` | None (`False`) | Intact — UI mock only |
| 6 | `apps/dashboard/src/pages/EnhancementLab.jsx` | `8,942` | None (`False`) | Intact — UI shell pending real `engines/enhancement` |
| 7 | `apps/dashboard/src/pages/ManagementSuite.jsx` | `8,298` | None (`False`) | Intact — UI mock only |
| 8 | `apps/dashboard/src/pages/MultiPublishing.jsx` | `5,264` | None (`False`) | Intact — UI mock only |
| 9 | `apps/dashboard/src/pages/SmartReframeStudio.jsx` | `7,128` | None (`False`) | Intact — UI shell pending real Reflow/Reframe integration |
| 10 | `apps/dashboard/src/pages/ThumbnailStudio.jsx` | `4,989` | None (`False`) | Intact — UI mock only |

---

## 4. Flagged Non-Critical Items Deferred Beyond Day 2

- **Stale Documentation (`docs/`):** Multiple Phase 01/02/03 markdown docs (`docs/OPEN-SOURCE-AUDIT.md`, `licenses/ATTRIBUTION.md`) contain unverified/stale stack claims (listed in `CREATOR_ENGINE_IP_PROVENANCE_REGISTER.md`).
- **Outdated Test Endpoints (`apps/api/tests/test_api_v1.py`):** Checks 10 and 12 call `/media/` and `/jobs/` which were consolidated into `/media/upload` / `/jobs/submit` (`media_and_jobs.py`); preserved honestly as explicit legacy integration checks rather than modified or deleted.
- **Uncollected Standalone Async Suites:** `tests/test_phase3_api.py` (`run_all_tests`) and `tests/test_phase4_ai.py` (`run_tests`) lack `test_*` function names and write to default DB settings unless isolated in Day 3/Phase security & DB test hardening.
