# Creator Engine — Intellectual Property Assignment Schedule (`docs/IP_ASSIGNMENT_SCHEDULE.md`)

**Schedule Classification:** Preliminary Legal Assignment Inventory (`2026-12-16`)  
**Frozen Git Baseline:** `dev/acquisition-mvp` (Day 12 commit `0bfd40b2cc1110db6592dbf6512d861eaa361bc3` -> Day 13 checkpoint commit)  
**Critical IP Rule:** Transfers **only** clean-room Creator Engine rights verified as authored internally (pending execution of `CB-05` Deed); **zero patent rights, registered trademarks, third-party OSS ownership, or unrelated UniEraX IP are included**.

---

## 1. Granular Rights Separation Matrix (Section 12)

| IP / Right Category | What Transfers to Buyer at Closing | What Does NOT Transfer / Restrictions |
| :--- | :--- | :--- |
| **1. Copyright Assignment** | Worldwide exclusive copyright in original code/schemas/tests authored inside Schedule A (`apps/studio`, `apps/api`, `apps/worker`, `engines/*`, `packages/*`, `database/alembic/*`). | Third-party OSS copyrights; quarantined `apps/brand-studio/` (`@hatch` ToS); UniEraX unrelated repos. *(Requires `CB-05` signed deed.)* |
| **2. Software Source Transfer** | Complete Git clean-room snapshot + `dist_rc` verified clean archive (`411` files, `0` leaks). | Private DBs (`unierax.db`, `app.db*`), `.env`, host GPL FFmpeg, internal M&A pricing/CRM files. |
| **3. Product Branding Rights** | Standalone **Creator Engine** unregistered product name, pitch identity palette (`sales-kit/BRAND_IDENTITY.md`), UI icon/layout arrangements. | **UniEraX** parent trade name, corporate logo, and domains (Buyer strips `UniEraX` labels within `14–30` days via `DEFAULT_WHITE_LABEL_CONFIG`). *(No trademark registration claimed.)* |
| **4. Documentation Rights** | Right to modify, host, and distribute `README.md`, `INSTALLATION.md`, `API-REFERENCE.md`, `DATABASE-SCHEMA.md`, `BUYER_HANDOVER_GUIDE.md`, and sales deck/videos (`20–24`). | Seller's confidential Day 8–13 internal valuation, negotiation, and buyer-CRM strategy folders. |
| **5. Commercial Usage Rights** | Unrestricted right for Buyer to commercialize, white-label, SaaS-host, or sublicense Creator Engine code globally. | Must comply with third-party notices & media codec rules (`CB-01..03`). |
| **6. Third-Party Licenses** | Pass-through rights solely under upstream `MIT`, `ISC`, `BSD-3`, `Apache-2.0`, `MPL-2.0`, `LGPL-2.1+` terms (`SBOM_RELEASE_RC1.cdx.json`). | `GPL-3.0-or-later` host `BtbN.FFmpeg.GPL` is excluded entirely. |

---

## 2. Component-Level Schedule C Ownership Table

| Component Name | Repo Location | Version | Commit Anchor | Original Author / Contributor | Ownership Evidence & Dependency Notes | Transferability |
| :--- | :--- | :---: | :---: | :--- | :--- | :---: |
| **Unified Clean-Room Studio** | `apps/studio/` | `1.0.0` | `0bfd40b` | UniEraX Founder *(Day 5–7)* | Authored in clean repo (`0` `@hatch`); imports MIT `react`, `react-dom` | **Transferable** *(once `CB-05` signed)* |
| **Shared TS Contracts & SDK** | `packages/{shared-contracts,scene-engine,brand-engine,sdk}/` | `1.0.0` | `0bfd40b` | UniEraX Founder *(Day 4–6)* | `0` third-party code copied; `test_ts_contracts.mjs` verified | **Transferable** *(once `CB-05` signed)* |
| **FastAPI Backend & Security** | `apps/api/`, `apps/worker/` | `1.0.0-RC.1` | `0bfd40b` | UniEraX Founder *(Phase 02 + Day 3–7)* | Authored Python code; depends on MIT/BSD PyPI libs (`requirements.txt`) | **Transferable** *(once `CB-05` signed)* |
| **SceneGraph & Reflow Engine** | `engines/reflow/` | `1.0.0` | `0bfd40b` | UniEraX Founder *(Day 4–6)* | Pure Python deterministic solver + schemas; zero external patent claims | **Transferable** *(once `CB-05` signed)* |
| **BrandDNA & QualityGate** | `engines/quality/` | `1.0.0` | `0bfd40b` | UniEraX Founder *(Day 4–6)* | Clean-room rules validator (`WCAG`, lexicon, geometry) | **Transferable** *(once `CB-05` signed)* |
| **Workflow DAG & Batch Engine** | `engines/campaign/` | `1.0.0` | `0bfd40b` | UniEraX Founder *(Day 5–6)* | Stateful DAG + CSV variable substitution + ZIP bundler | **Transferable** *(once `CB-05` signed)* |
| **AI Provider Registry** | `engines/intelligence/` | `1.1.0` | `0bfd40b` | UniEraX Founder *(Day 5–7)* | Submits HTTP via `httpx` (BSD-3); buyer supplies own LLM keys/models | **Transferable** *(once `CB-05` signed)* |
| **Media & Rendering Adapters** | `engines/{rendering,audio_analysis,media,reframing,clipping,scene_analysis,transcription,captions,enhancement,orchestration,shared_contracts}/` | `1.0.0-RC.1` | `0bfd40b` | UniEraX Founder | Own Python wrapper code transfers; underlying `opencv-python`, `av`, `scenedetect`, `faster-whisper`, & external `FFmpeg` remain upstream OSS (`CB-01..03`) | **Code Transfers; Media Deps `CB-01..03` Governed** |
| **Alembic DB Schemas (`0001..0003`)** | `database/alembic/`, `database/migrations/` | `0003` | `0bfd40b` | UniEraX Founder | Original SQLAlchemy/SQL DDL; `0` PII rows included | **Transferable** *(once `CB-05` signed)* |
| **Demo Assets & Landing Site** | `acquisition/{20..26}-*`, `packages/shared/sampleMedia.js` | `1.0.0` | `0bfd40b` | UniEraX Founder *(Day 9)* | Procedural SVG + self-captured screenshots/WebM demo (`0` Unsplash) | **Transferable** *(once `CB-05` signed)* |
| **Quarantined Hatch Code *(EXCLUDED)*** | `apps/brand-studio/` | Legacy | `aa68e00` | Hatch / Mixed | Unknown ToS export ownership -> **Excluded from Schedule C & Release ZIP** (`CB-04`) | **NON-TRANSFERABLE (Excluded)** |
