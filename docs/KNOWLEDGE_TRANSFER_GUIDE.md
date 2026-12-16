# Creator Engine — Engineering Knowledge Transfer Guide (`docs/KNOWLEDGE_TRANSFER_GUIDE.md`)

**Prepared For:** Independent Acquirer Engineering Team (`2026-12-16`)  
**Format Honesty Notice:** Written structured walkthrough scripts & hands-on terminal exercises (`PKR 0`). *Note: Aside from the single `~75s` product UI overview WebM inside `acquisition/24-demo-videos/`, no pre-recorded developer screen-share videos of Sessions 1–6 exist — these sessions are designed to be delivered live during Stage-4/Post-Closing Technical Onboarding (`TRANSITION_SUPPORT_OPTIONS.md`).*

---

## Six Structured Onboarding Sessions (Day 14 Section 15)

### Session 1 — Product Overview & Honest Capability Boundaries (`45 min`)
- **Agenda:** Review [CREATOR_ENGINE_MASTER_DOCUMENT.md](CREATOR_ENGINE_MASTER_DOCUMENT.md) & [FINAL_FUNCTIONALITY_MATRIX.md](FINAL_FUNCTIONALITY_MATRIX.md); distinguish the **9 live clean-room studios** (`apps/studio`) from **3 partial** (`Image`, `Smart Clipping` backend-only, `Analytics`) and **3 excluded** (`AI Video`, `Animation`, `Publishing OAuth`) items, plus legacy `apps/dashboard` vs quarantined `apps/brand-studio`.
- **Hands-On Exercise 1:** Open `apps/studio/src/App.tsx` lines 1–90 and trace the lazy-loaded tab components (`overview`, `brands`, `design`, `campaigns`, `workflows`, `batch`, `writing`, `assets`, `reviews`).

### Session 2 — System Architecture, API, Database & Monorepo Packages (`60 min`)
- **Agenda:** Trace FastAPI app boot (`apps/api/app/main.py` -> lifespan DB init + `worker_service` + `api_router` mounting `80` paths / `92` operations), 38 ORM / 39 SQLite tables across Alembic `0001..0003`, and `@creator-engine/*` TS workspace SDK.
- **Hands-On Exercise 2:** Run `python -m alembic -c database/alembic/alembic.ini upgrade head` against a temporary SQLite path and run `node tests/test_ts_contracts.mjs` to inspect shared Python/TS JSON schemas.

### Session 3 — Core Engines Deep-Dive: SceneGraph, BrandDNA, QualityGate & DAG (`60 min`)
- **Agenda:** Walk through `engines/reflow/` (`scene_graph.py`, `reflow_solver.py`), `engines/quality/brand_dna.py`, and `engines/campaign/` (`workflow_engine.py`, `batch_engine.py`, `factory.py`). Understand `$dna.*` token resolution, `compute_scene_hash`, WCAG blocking checks, and `retry-from-step` DAG recovery.
- **Hands-On Exercise 3:** Add a custom `aspect_ratio` preset in `engines/shared_contracts` & `packages/shared-contracts`, trigger a mock violation in `BrandDNA`, and verify `QualityGate` auto-fix.

### Session 4 — AI Provider Architecture, Rendering & Media Pipeline (`60 min`)
- **Agenda:** Inspect `engines/intelligence/provider_registry.py` (`deterministic`, `Ollama`, `BYOK`, `Gemini`, `AIProviderUnavailableError`), `creative_renderer.py` (SVG/OpenCV PNG/PDF 1.4/ZIP), `audio_processor.py` (WAV/64-bin waveforms), and `ffmpeg_base.py` (`FFMPEG_PATH`, `MEDIA_REQUIRE_LGPL=true`, WebM VP9/Opus defaults vs `CB-01..03`).
- **Hands-On Exercise 4:** Run `python scripts/create_acquisition_demo.py --out-dir $env:TEMP\kt_demo` and open the generated `hero.svg`, `hero.png`, `hero.pdf`, `demo_mastered.wav`, `demo_vertical_9x16.webm`, and `acquisition-sample-pack_bundle.zip`.

### Session 5 — Security Controls, Testing Matrix & Dependency Governance (`45 min`)
- **Agenda:** Inspect `apps/api/app/core/{auth.py,dependencies.py,storage_security.py}` (Argon2id `m=65536`, `RevokedToken`, 5-role RBAC, `realpath` traversal lock, magic-byte blocks), `SEC-01..05` hardening items, and `SBOM_RELEASE_RC1.cdx.json` (`358` components).
- **Hands-On Exercise 5:** Run `python -m pytest -q` (inspect `48 passed, 1 skipped` + why `test_security_matrix.py` tests 4 synthetic tenants), `node scripts/test-runner.js`, and `npm audit`.

### Session 6 — Clean Deployment & Full Production Workflow Verification (`60 min`)
- **Agenda:** Walk through `INSTALLATION.md` and `FINAL_TECHNICAL_HANDOVER.md`: configure PostgreSQL + `SECRET_KEY` (`128` hex chars) + LGPL FFmpeg, execute end-to-end `Register -> BrandDNA -> Writing -> Campaign Factory -> Batch CSV -> Restart Recovery`, verify clean backup/restore, and run `FINAL_TECHNICAL_ACCEPTANCE.md` `18`-point sign-off.
- **Capstone Exercise 6:** Boot API + Studio locally on an isolated blank DB, run one full Campaign ZIP + Restart Recovery check, verify `CHECKSUMS.sha256`, and tear down cleanly.
