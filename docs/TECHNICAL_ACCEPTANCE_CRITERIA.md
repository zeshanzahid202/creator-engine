# Creator Engine — Proposed Technical Acceptance Criteria (`docs/TECHNICAL_ACCEPTANCE_CRITERIA.md`)

**Status:** **Non-Binding Proposed Closing Framework** *(Subject to bilateral negotiation and inclusion inside the executed Asset Purchase Agreement / Closing Schedule)*  
**Target Package:** `Creator Engine v1.0.0-RC.1` Clean-Room Release  

> **Contractual Note:** Nothing below imposes unilateral conditions on either party; final test thresholds, inspection window (`3–5 business days` recommended), and escrow release triggers must be mutually agreed by buyer and seller legal counsel.

---

## 15 Mutually Verifiable Technical Acceptance Criteria (Section 22)

| # | Acceptance Criterion | Objective Verification Command / Method | Mutual Pass Threshold |
| :-: | :--- | :--- | :--- |
| **1** | **Agreed Source Code Completeness** | Compare delivered `git archive` / ZIP contents against APA Schedule A file inventory (`148` core files / clean-room workspace). | Zero missing core source modules (`apps/studio`, `apps/api`, `apps/worker`, `engines/*`, `packages/*`, `database/alembic/*`). |
| **2** | **Exact Git Commit Match** | `git rev-parse HEAD` & signed `release/RELEASE_MANIFEST.json` commit SHA verification. | Delivered tree hash matches exact closing commit recorded in APA Schedule A. |
| **3** | **Cryptographic Checksum Verification** | `sha256sum -c release/CHECKSUMS.sha256` (Windows: `Get-FileHash -Algorithm SHA256`). | `100%` byte-for-byte SHA-256 match on release archive, SBOMs, and notice files. |
| **4** | **Reproducible Installation** | Follow `INSTALLATION.md` in clean isolated virtualenv / container (`npm install`, `pip install -r apps/api/requirements.txt`, `tsc`, Vite build). | Clean dependency resolution, `5/5` strict `tsc` checks passing, clean `apps/studio` build. |
| **5** | **Dependency Documentation** | Inspect `apps/api/requirements.txt`, `package.json`, `package-lock.json`, `SBOM_RELEASE_RC1.cdx.json`. | Every runtime dependency accounted for; Day 12 missing-import gap verified fixed. |
| **6** | **Core Functional Verification** | Execute `python -m pytest --ignore=_backups -q`, `node tests/test_ts_contracts.mjs`, and `scripts/create_acquisition_demo.py`. | Zero unexpected test failures (`>= 48` pytest pass, Playwright skipped only if headless browser unconfigured). |
| **7** | **Supported Format Export Verification** | Run `create_acquisition_demo.py` or live `/campaigns/{id}/export-zip` + `/audio/process-wav` + `/media/{id}/reframe`. | Valid, readable outputs generated (`SVG`, `PNG`, `JPEG`, `PDF`, `WAV`, `WebM`, `ZIP` w/ manifest). |
| **8** | **Database Migration Execution** | Run `alembic -c database/alembic/alembic.ini upgrade head` on blank SQLite / buyer Postgres target. | All `0001..0003` revisions execute cleanly creating all `38` ORM / `39` runtime SQLite tables. |
| **9** | **Proprietary Asset Separation** | Inspect archive manifest + clean-room `@hatch` grep (`0` code refs outside exclusions) + Schedule B exclusions. | Zero `apps/brand-studio/`, UniEraX, Business OS, OneCity, Q-SAFE, or AIX-500 contamination. |
| **10** | **Third-Party Obligation Disclosure** | Inspect `docs/THIRD_PARTY_NOTICES.md`, `docs/COMMERCIAL_LICENSE_REVIEW.md`, and `SBOM_RELEASE_RC1.cdx.json`. | GPLv3 dev FFmpeg excluded; LGPL/codec/wheel notices disclosed openly (`CB-01..03`). |
| **11** | **Technical & Handover Documentation** | Verify presence of `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md`, `docs/API-REFERENCE.md`, `docs/DATABASE-SCHEMA.md`, `docs/BUYER_HANDOVER_GUIDE.md`. | All agreed onboarding manuals readable inside transferred package. |
| **12** | **Restricted Component Exclusion** | Confirm `apps/brand-studio/`, host `ffmpeg.exe`, and unverified external binaries are absent from deliverable ZIP. | Zero restricted binaries/directories shipped in clean-room handover archive. |
| **13** | **Seller Credential & DB Scrubbing** | Run secret scan + `.env` / `*.db` check on handover bundle. | Zero `.env` secrets, API keys, private emails, or local `storage/*.db` files present. |
| **14** | **Buyer Independent Account Bootstrap** | Start server with buyer's fresh `SECRET_KEY` (`>= 64` chars), register fresh owner account via `/auth/register`, create workspace & brand. | Buyer achieves 100% administrative ownership without any UniEraX account or external SaaS token. |
| **15** | **Transition Support Schedule** | Verify mutual sign-off on capped remote hours (`Option B: 15h / 14d` or `Option C: 30–40h / 30d` in Transition Services Agreement). | Clear hourly cap, communication channel, and completion sign-off criteria documented. |
