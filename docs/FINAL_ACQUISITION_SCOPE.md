# Creator Engine — Final Acquisition Asset Scope & Exclusions (`docs/FINAL_ACQUISITION_SCOPE.md`)

**Document Status:** Definitive Scope & Firewall Baseline (`2026-12-16`)  
**Proposed Transaction Target:** Complete Software Assets & Transferable Proprietary Intellectual Property of **Creator Engine (`v1.0.0-RC.1`)** ONLY.  
**Parent Brand Protection:** **UniEraX** entity, trademarks, unrelated products, and private accounts are **100% excluded**.

---

## 1. Included Acquisition Assets (`Schedule A — Verified Inventory`)

### 1.1 Software Assets
| Asset Group | Exact Paths Included | Ownership Basis | Functionality & Transferability Status | Restrictions / Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Clean-Room Studio UI** | `apps/studio/` (`2,805+` LOC TS/React/CSS, `4` Vite build chunks) | Clean-room UniEraX code *(pending `CB-05`)* + MIT/ISC deps | **Verified Live** (`9` active integrated tabs) | Transferable via rebrandable `DEFAULT_WHITE_LABEL_CONFIG`. |
| **Shared TypeScript Packages & SDK** | `packages/shared-contracts/`, `packages/scene-engine/`, `packages/brand-engine/`, `packages/sdk/` | Clean-room UniEraX TS IP *(pending `CB-05`)* | **Verified Live** (`5/5` strict `tsc`, `test_ts_contracts.mjs`) | Python/TS schema parity verified. |
| **FastAPI Backend & Async Worker** | `apps/api/` (`80` paths / `92` HTTP ops, Argon2id auth, RBAC, updated `requirements.txt`), `apps/worker/` | Clean-room UniEraX Python IP *(pending `CB-05`)* | **Verified Live** (`30.33s` independent boot & E2E) | Requires Postgres/Celery/Redis for cloud multi-tenant scale. |
| **Core Engines (`15` dirs)** | `engines/{reflow,quality,campaign,intelligence,rendering,audio_analysis,media,orchestration,reframing,clipping,scene_analysis,shared_contracts,transcription,captions,enhancement}/` | Clean-room Python IP *(pending `CB-05`)* | **Verified Live** (Reflow, BrandDNA, DAG, Batch, Render, Audio, Video) | FFmpeg via subprocess (`CB-01` LGPL runtime req.); `cv2`/`av`/`ctranslate2` (`CB-03`). |
| **Database Schemas & Migrations** | `database/alembic/` (`versions/0001..0003`, `38` ORM / `39` SQLite tables), `database/migrations/` | Clean-room Schema IP *(pending `CB-05`)* | **Verified Live** (`alembic upgrade head` in `5.49s`) | Clean DDL with zero customer PII. |
| **QA, Benchmarks & Build Scripts** | `tests/` (`48 passed, 1 skipped` pytest), `scripts/` (`build_release_rc.py`, `create_acquisition_demo.py`, `test-runner.js`, `start-local.*`) | Clean-room QA/DevOps *(pending `CB-05`)* | **Verified Live** | Playwright Chromium test skipped offline (`CB-07`). |
| **Installation & Architecture Docs** | `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md`, `docs/*` (Buyer-facing architecture/API/DB/security), `SBOM_RELEASE_RC1.cdx.json` | Clean-room Docs *(pending `CB-05`)* | **Verified Current** | Internal M&A valuation/CRM docs strictly withheld from transfer ZIP. |

### 1.2 Intellectual Property Scope *(Transferable Subject to `CB-05` Assignment Deed)*
- Proprietary **SceneGraph v1.0** schema, 5-stage reflow math, and renderer adapters (`engines/reflow/`, `packages/scene-engine`).
- Proprietary **BrandDNA v1.0** rule specification and explainable **QualityGate** (`engines/quality/`, `packages/brand-engine`).
- **Creative Production Engine** (7-step Workflow DAG + failure recovery + CSV/JSON Batch engine in `engines/campaign/`).
- **Provider-Independent AI Adapter Registry** (`engines/intelligence/provider_registry.py`, `PROMPT_VERSION = "v1.1.0"`).
- **Clean-Room UI/UX & SDK Design** (`apps/studio/`, `packages/sdk/`).  
*(Zero patent rights or third-party OSS copyrights are claimed or sold as UniEraX proprietary IP.)*

### 1.3 Commercial & Product Identity Assets *(Where Separable & Transferable)*
- Standalone **Creator Engine** product name/identity assets *(detaching parent "UniEraX" prefix post-closing)*, reusable starter scene templates (`tpl_product_launch`, etc.), local procedural SVG sample media, `acquisition/20-pitch-deck/`, `21-executive-brief/`, `22-landing-page/`, `23-product-screenshots/` (`12` screenshots), and `24-demo-videos/` (`~75s` VP9 WebM).
- *Optional Legacy Frontend (`Buyer Election`):* `apps/dashboard/` & `apps/website/` (`58` files, `9,469` LOC) — if elected, buyer acknowledges static mock screens inside `apps/dashboard` (`MultiPublishing.jsx`, etc.) are non-functional UI prototypes.

---

## 2. Explicitly Excluded Assets (`Schedule B — UniEraX Non-Transferable Firewall`)

Verified **`0` code imports** exist between Creator Engine and any excluded UniEraX asset below:
1. **UniEraX Corporate Ownership, Equity, Trademarks & Domains.**
2. **All Independent UniEraX Products & R&D:** **UniEraX Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, and all remaining six planned UniEraX commercial products / internal AI agents.
3. **Quarantined Legacy Code (`apps/brand-studio/`):** `21` files (`5,626` LOC) + `@hatch/space-sdk` + `346` isolated Node packages (`CB-04`).
4. **Private Databases, Secrets & Accounts:** `storage/unierax.db`, `storage/temporary/audit_isolated_test.db`, `apps/brand-studio/app.db*`, `_backups/`, `.env*`, personal email accounts, personal cloud accounts, personal AI subscriptions, and personal API keys.
5. **Restricted / Non-Transferable Third-Party Components:** Host workstation `BtbN.FFmpeg.GPL` (`ffmpeg.exe`/`ffprobe.exe`, `GPL-3.0-or-later`, `CB-01`) and third-party OSS copyrights (passed strictly under upstream MIT/BSD/Apache/MPL/LGPL terms).
6. **Confidential Seller M&A Strategy Files:** Internal buyer CRM, pricing floors, and negotiation playbooks (`acquisition/14–19`, `27–49`, `51–58`).
