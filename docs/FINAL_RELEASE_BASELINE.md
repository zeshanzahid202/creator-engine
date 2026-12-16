# Creator Engine — Final Product Version Freeze Baseline (`docs/FINAL_RELEASE_BASELINE.md`)

**Frozen Release Identifier:** `Creator Engine v1.0.0-RC.1` *(Internal Evaluation & Acquisition Baseline)*  
**Target Git Branch:** `dev/acquisition-mvp`  
**Pre-Day-13 Verified Snapshot:** `0bfd40b2cc1110db6592dbf6512d861eaa361bc3` *(Final Day 13 checkpoint commit updates docs/manifests cleanly without feature code changes)*  
**Distribution Status:** **`INTERNAL EVALUATION ONLY`** *(Not classified as a commercially cleared public binary release until `CB-01..03` & `CB-05` clear.)*

---

## 1. Frozen Feature & Verification Gate Record (`2026-12-16`)

| Verification Check | Exact Verified Output | Freeze Status |
| :--- | :--- | :---: |
| **Feature Freeze Rule** | Zero speculative new studio features added post-RC1; only `apps/api/requirements.txt` import manifest fix & release script exclusion hardening applied on Day 12. | **LOCKED** |
| **Backend & Security Pytest (`python -m pytest --ignore=_backups -q`)** | **`48 passed, 1 skipped, 1 warning`** in `120.15s` (`CB-07` offline Playwright skipped cleanly). | **VERIFIED** |
| **Monorepo & Contract Runners** | `node scripts/test-runner.js` (**`93 Passed, 0 Failed`**) + `node tests/test_ts_contracts.mjs` (**Passed**) + `npm run typecheck:studio` (**5/5 clean**). | **VERIFIED** |
| **Production UI Bundles (`npm run build:*`)** | `apps/studio`: `4` chunks (`165.06 kB` max JS); `apps/dashboard`: `25` chunks (`396.23 kB`); `apps/website`: `1` chunk (`276.16 kB`). | **VERIFIED** |
| **Database Schema & Alembic** | `38` SQLAlchemy ORM tables (`39` runtime SQLite tables w/ `alembic_version`) via migrations `0001 -> 0002 -> 0003`. | **VERIFIED** |
| **Standalone Clean Install + Restart Recovery** | Clean ZIP (`437` files) migrated (`5.49s`), booted (`8.57s`), ran Campaign/Batch/Writing, restarted (`5.84s`), recovered saved project (`30.33s` total). | **VERIFIED** |
| **Supported Export Format Integrity** | Verified readable `SVG` (`1,784` B), `PNG` (`43.8–54.4 KB`), `PDF` (`66.3–79.4 KB`), `WAV` (`1.5s`), `WebM VP9/Opus` (`13,365` B), & SHA-256 `ZIP`. | **VERIFIED** |
| **Clean-Room Package Manifest & Checksums** | `release/RELEASE_MANIFEST.json`, `release/CHECKSUMS.sha256`, `dist_rc/creator-engine-v1.0.0-RC.1.zip` (`411` files, `0` leaks, `79` internal/quarantined excluded). | **VERIFIED** |

---

## 2. Disclosed Unresolved Technical & Legal Items on Frozen Baseline
1. **`CB-01 / CB-02` (Media Runtime):** Host workstation uses `GPL-3.0-or-later` FFmpeg; release ZIP excludes binaries and configures `MEDIA_REQUIRE_LGPL=true` + WebM VP9/Opus defaults.
2. **`CB-03` (Media Wheels):** `opencv-python 5.1.0.95`, `av 19.0.2`, and optional `ctranslate2 4.9.0` bundled DLL notices require buyer/counsel check for frozen containers.
3. **`CB-05` (Legal Title):** Formal written Founder IP Assignment Deed still required pre-closing.
4. **Known Product Boundaries (`ACQUISITION_RISK_REGISTER.md`):** No AI video diffusion, no keyframe animation, no live social OAuth publishing, no headless `apps/studio` tabs for Smart Clipping / Image Brush, and synchronous worker execution on SQLite (PostgreSQL + Celery/Redis recommended for high-scale multi-tenant SaaS).
