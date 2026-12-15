# Verification Evidence Index

Full execution logs and command summary: [`docs/FINAL_TEST_REPORT.md`](../../docs/FINAL_TEST_REPORT.md).

## Summary of Post-Edit Verification Runs
- **Python Full Suite (`python -m pytest --ignore=_backups -v`):** `48 passed, 1 skipped` (`test_api_v1_live`), `0 failed` (covers Alembic `0001..0003`, BrandDNA, SceneGraph, Day 5 pipeline, Day 6 workflows/batch/audio/video/Gemini, Day 7 Scenarios A–D + 10-run consecutive stability + RC packager, Rendering, Media Runtime, Security Matrix, Phase 3/4).
- **TypeScript & Builds:** `npm run typecheck` (`studio`, `shared-contracts`, `scene-engine`, `brand-engine`, `sdk`, `brand-studio`: `RC=0`), all 4 Vite builds (`RC=0`), `node tests/test_ts_contracts.mjs` (`RC=0`), `node scripts/test-runner.js` (`93 Passed, 0 Failed`).
- **Clean Install From RC Archive:** Extracted `dist_rc/creator-engine-v1.0.0-RC.1.zip` -> `npm ci --prefer-offline` -> `typecheck:studio` -> `build:studio` -> `create_acquisition_demo.py` -> `CLEAN_INSTALL_VERIFIED=TRUE`.
- **Live Browser QA (`127.0.0.1:3012`):** Auth, Theme Toggle, BrandDNA, Campaign Factory ZIP, Design Studio PNG/PDF/SVG/Duplicate/Auto-Fix/Save Revision/JSON Backup, Video Timeline selectors -> `0` console errors, `0` HTTP 500s (`50` live requests verified in Day 7 run + Day 6 Workflow DAG 7/7 & Batch 3/3 ZIP QA).
- **Protected DB Integrity:** All 5 original SQLite DB & WAL SHA-256 checksums unchanged.
