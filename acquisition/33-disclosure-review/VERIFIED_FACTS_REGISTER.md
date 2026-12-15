# Creator Engine — Verified Commercial & Technical Facts Register

**Audit Date:** 2026-12-15  
**Target Baseline:** `Creator Engine v1.0.0-RC.1` (`dev/acquisition-mvp`, commit `b831f5d`)  
**Rule:** Every statistic, capability, benchmark, license note, competitor comparison, or valuation figure used in Day 9 pitch decks, briefs, landing pages, videos, and outreach templates **MUST trace back to a verified row in this register**. Claims outside this register are strictly forbidden.

---

## 1. Verified Technical & Engineering Facts

| Fact ID | Approved Claim | Verbatim Evidence Source | Allowed Disclosure Stage |
| :---: | :--- | :--- | :---: |
| **F-01** | Clean-room core spans `144` source/test/script files totaling `24,554 LOC` across `apps/studio`, `apps/api`, `apps/worker`, `engines`, `packages`, `database`, `tests`, `scripts` (`335` clean-room tracked files in RC archive). | Repo LOC count + `RELEASE_MANIFEST_v1.0.0-RC.1.json` | Stage 2–3 |
| **F-02** | Automated test posture: `48 passed, 1 skipped` (`test_api_v1_live`), `0 failed` pytest; `6/6` TypeScript packages pass; `4/4` Vite builds pass; `93/93` JS runner tests pass; `0` npm vulnerabilities. | `docs/FINAL_TEST_REPORT.md` | Stage 1–3 |
| **F-03** | Clean-install verified: `creator-engine-v1.0.0-RC.1.zip` extracted into clean temp folder passed `npm ci --prefer-offline`, `typecheck:studio`, `build:studio` (`4.78s`), and `create_acquisition_demo.py` (`CLEAN_INSTALL_VERIFIED=TRUE`). | `docs/RELEASE_READINESS_REPORT.md` | Stage 2–3 |
| **F-04** | Shared Python (`engines/reflow`) and TypeScript (`@creator-engine/scene-engine`) `SceneGraph v1.0` with `1:1` schema parity (`test_ts_contracts.mjs`), deterministic 4-ratio reflow (`1:1`, `9:16`, `16:9`, `4:5`), nesting/grouping/locking/align/crops/masks/gradients, revisions, and schema-validated `JSON Backup`/`Restore JSON`. | `docs/FINAL_PRODUCT_AUDIT.md`, `acquisition/13-competitor-analysis/COMPETITIVE_ADVANTAGES.md` | Stage 1–3 |
| **F-05** | `BrandDNA v1.0` & explainable `QualityGate` (`QG-01..06`): enforces WCAG contrast (`16.61:1` verified live), palette tolerance, typography rules, corner-radius bounds, logo safe zones, and restricted lexical terms with `correction_suggestion` and `apply_quality_auto_fixes()`. | `docs/FINAL_PRODUCT_AUDIT.md` | Stage 1–3 |
| **F-06** | Persistent 7-step `WorkflowDAG` (`Alembic 0001..0003`, `39` SQL tables) with step retries & cancellation; `10/10` consecutive soak runs completed with `< 64.0 MB` traced delta and zero DB lock errors. | `docs/PERFORMANCE_BENCHMARKS.md` | Stage 1–3 |
| **F-07** | `BatchEngine`: parses CSV/JSON catalogs, performs `{{var}}` template substitution, gates variants via `BrandDNA`, isolates per-item failures (`retry`), and bundles SHA-256 `manifest.json` ZIP packages (`3/3` demo & live verified). | `docs/FINAL_PRODUCT_AUDIT.md` | Stage 1–3 |
| **F-08** | Verified export formats: `SVG 1.1`, `PNG` (OpenCV BGR), `JPEG`, `PDF 1.4`, `WAV` (NumPy waveform + FFmpeg fade/gain/normalize/mix), `WebM` (VP9/Opus multi-clip video + image overlay + RGBA text + audio track muxing), and SHA-256 `ZIP`. | `docs/FINAL_PRODUCT_AUDIT.md`, `engines/rendering/` | Stage 1–3 |
| **F-09** | Peak traced Python render memory: `7.01 MB` (`-30.6%` vs Day 5); `apps/studio` initial JS entry `169.02 kB` (`53.67 kB` gzip). | `docs/PERFORMANCE_BENCHMARKS.md` | Stage 2–3 |
| **F-10** | Provider-agnostic AI routing (`provider_registry.py`): supports `deterministic` (zero-key offline), local `Ollama`, `BYOK` OpenAI-compatible, and `Gemini` REST (`x-goog-api-key`) with env-only secrets and explicit fail-closed `503` when unconfigured. | `docs/BUYER_HANDOVER_GUIDE.md` | Stage 1–3 |
| **F-11** | White-label ready (`DEFAULT_WHITE_LABEL_CONFIG` in `@creator-engine/shared-contracts`) + CycloneDX 1.5 BOM (`SBOM_RELEASE_RC1.cdx.json`, `358` components, `0` `@hatch` refs in clean-room scope). | `docs/RELEASE_READINESS_REPORT.md` | Stage 2–3 |
| **F-12** | **Honest Scope Limits:** `Image Studio` lacks interactive pixel drag-crop/brushes; `Project Settings` UI is minimal; multi-tenant Redis/Celery queue extraction & Playwright Chromium CI remain post-acquisition enhancements. | `docs/FINAL_PRODUCT_AUDIT.md` | Stage 2–3 *(disclose proactively)* |
| **F-13** | **Honest Legal & Commercial Posture:** Pre-revenue (`$0 ARR`, 0 paying customers). Classified **Internal Release Candidate** pending `CB-01..CB-05` clearance (LGPLv2.1+ FFmpeg binary substitution, H.264/AAC vs WebM VP9/Opus codec posture, Python wheel native DLL review, Hatch `apps/brand-studio` quarantine separation, and signed Founder IP Assignment Deed). | `docs/COMMERCIAL_BLOCKERS.md`, `acquisition/14-valuation-research/VALUATION_REPORT.md` | Stage 2–3 *(legal checklist)* |

---

## 2. Verified Commercial & Market Facts (Strict Exclusion of Internal Reserves)

| Fact ID | Approved Claim | Verbatim Evidence Source | Allowed Disclosure Stage |
| :---: | :--- | :--- | :---: |
| **M-01** | Creative Automation broader segment `$3.68B–$4.30B` (2025, `14.0%–27.2% CAGR`); narrow CMP `$1.2B–$1.3B` (2025–2026, `7.38% CAGR`). *Never sum across overlapping segments.* | `acquisition/12-market-intelligence/MARKET_RESEARCH.md` | Stage 1–3 |
| **M-02** | Core Digital Asset Management (DAM) `$6.2B–$6.6B` (2026, `15.1%–24.4% CAGR`); AI Workflow Orchestration `$14.03B–$17.2B` (`19.7%–35.3% CAGR`). | `acquisition/12-market-intelligence/MARKET_RESEARCH.md` | Stage 1–3 |
| **M-03** | Public M&A tuck-in pattern (2022–2026): Photoroom/GenerateBanners (May 2025), Frontify/TwicPics, Cloudinary/Indivio (Jan 2022), Smartly/Viralspace & Ad-Lib.io, Webflow/GSAP & Vidoso.ai. | `acquisition/14-valuation-research/COMPARABLE_TRANSACTIONS.csv` | Stage 1–3 |
| **V-01** | Internal Valuation Estimates: Replacement Cost `$79.2K–$160.6K` (mid-market); Post-`CB-01..05` Conservative `$35K–$65K`, Base Strategic `$75K–$140K`, Optimistic `$150K–$275K+` *(w/ pilots)*; Owner-review anchor `$125K` / reserve `$50K`. | `acquisition/14-valuation-research/VALUATION_REPORT.md` | **INTERNAL ONLY (`NEVER` public)** |
