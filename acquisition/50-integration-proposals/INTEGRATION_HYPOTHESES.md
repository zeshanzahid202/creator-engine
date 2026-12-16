# Creator Engine — Technical Integration Hypotheses (`acquisition/50-integration-proposals/`)

**Purpose:** Concrete architectural integration blueprints for the top strategic buyer archetypes so prospective CTOs/VPs of Engineering can evaluate integration feasibility, security boundaries, licensing impact, and engineering effort without hand-waving.

> **Verification Grounding Rule:** Every Creator Engine file, API endpoint, schema, and package named below is **verified in the current repository** (`v1.0.0-RC.1`). All buyer-side host system interfaces are explicitly labeled **Buyer Integration Hypothesis (Unverified External Architecture)** until validated jointly in Stage 3 Technical Evaluation.

---

## Integration Architecture Summary Matrix (8 Priority Archetypes)

| # | Archetype / Representative Buyers | Primary CE Components Used | Integration Style | Est. Engineering Effort | Key Licensing / Security Gate |
| :-: | :--- | :--- | :--- | :---: | :--- |
| **1** | **Enterprise Brand Portals (`Frontify`, `Papirfly`, `Templafy`)** | `BrandDNA v1.0`, `QualityGate`, `DesignCanvasStudio` | Embedded iframe/Micro-FE + REST Sync | `4–7 Weeks` | SSO/OIDC token federation + Postgres schema adapter |
| **2** | **Enterprise DAM Leaders (`Bynder`, `Canto`, `MediaValet`, `Fotoware`, `PhotoShelter`)** | `SceneGraph`, `Campaign Factory`, `Batch Engine` | Upstream Creation Plugin + DAM Webhook | `6–10 Weeks` | S3/GCS storage adapter replacing local disk root |
| **3** | **Programmable Media / Encoding APIs (`Cloudinary`, `Mux`, `Shotstack`)** | `Design Studio` UI + `BrandDNA` + `SceneGraph JSON` | Upstream Authoring Studio -> Buyer Render API | `4–8 Weeks` | Swap local FFmpeg/Pillow output sinks for buyer cloud URLs |
| **4** | **AI Visual Editors (`Photoroom`, `Pixlr/Designs.ai`)** | `SceneGraph`, `Reflow Solver`, `Batch CSV`, `BrandDNA` | Downstream Multi-Ratio Ad & Batch Layer | `3–6 Weeks` | Plug buyer's foreground-cutout / gen-fill URLs as `image` layers |
| **5** | **Ad-Tech / Creative Automation (`Smartly.io`, `Celtra`, `Storyteq`, `Channable`, `Abyssale`)** | `QualityGate`, `Reflow Solver`, `Campaign DAG`, `Provider Registry` | Headless SDK / REST Microservice + Feed Mapping | `5–8 Weeks` | Map buyer ad-feed JSON into `BatchJob` CSV/JSON rows |
| **6** | **Marketing Automation / DXP (`HubSpot`, `Sitecore`, `Acquia`, `Optimizely`, `Wedia`)** | Full Clean-Room Stack (`apps/studio` + `apps/api`) | Embedded Campaign Creation Module (`White-Label`) | `8–12 Weeks` | Tenant RBAC bridge + LGPL FFmpeg (`CB-01`) + OAuth hooks |
| **7** | **Agency / White-Label Platforms (`Vendasta`, `GoHighLevel`, `Brandtech Group`, `Media.Monks`)** | Full Stack + `@creator-engine/shared-contracts` (`DEFAULT_WHITE_LABEL_CONFIG`) | Multi-Tenant Standalone Deployment + Sub-Brand Reskin | `3–6 Weeks` | Postgres migration + white-label theme tokens + S3 blobs |
| **8** | **SMB Web / E-Commerce Ecosystems (`Wix`, `Webflow`, `Shopify`, `Cimpress`)** | `BrandDNA`, `Design Studio`, `Writing Studio`, `Batch` | Native Merchant Marketing Companion App | `6–10 Weeks` | Merchant catalog sync -> `BatchJob` product cards |

---

## Detailed Integration Blueprints (`#1 – #8`)

### 1. Enterprise Brand Portals (`Frontify`, `Papirfly`, `Templafy`)
- **Gap in Buyer Platform *(Hypothetical based on public docs)*:** Strong guideline documentation portals and static template libraries; weak programmatic cross-format creative compliance enforcement & multi-track audio/video timelines.
- **CE Components Selected (Verified):** `engines/quality/brand_dna.py` (`BrandDNAV1`), `@creator-engine/brand-engine`, `engines/reflow/` (`SceneGraphV1`, `reflow_solver.py`), `apps/studio/src/components/DesignCanvasStudio.tsx`.
- **Integration Boundary:** Extract Buyer portal tokens (colors, typography, logo URLs) into `BrandDNAV1` JSON via `/api/v1/brands`; embed `DesignCanvasStudio` & `QualityGate` panel as "Create & Validate Asset" view inside portal.
- **API / SDK Interfaces:** `@creator-engine/sdk` (`CreatorEngineClient`), `POST /api/v1/brands`, `POST /api/v1/scenes/{id}/reflow`, `POST /api/v1/scenes/{id}/validate`, SVG/PNG/PDF exports back into buyer portal library.
- **Data Migration / Schema:** Map `BrandKit` / `BrandDNAVersion` IDs to buyer `brand_portal_id` foreign keys; PostgreSQL runtime via existing SQLAlchemy async models.
- **Security & Access Control:** Replace standalone `/api/v1/auth` login screen with buyer OIDC/JWT assertion verified in `app/core/dependencies.py` (`get_current_user` adapter), preserving server-side `get_user_workspace_role`.
- **OSS / FFmpeg Impact:** Pure SVG/PNG/PDF graphic workflows trigger **zero** FFmpeg GPL/patent exposure; video flows require buyer-supplied LGPL FFmpeg (`MEDIA_REQUIRE_LGPL=true`).
- **Estimated Integration Effort:** **4–7 engineering weeks** (2 engineers).

### 2. Enterprise DAM Leaders (`Bynder`, `Canto`, `MediaValet`, `Fotoware`, `PhotoShelter`)
- **Gap in Buyer Platform *(Hypothetical)*:** Passive storage/search repositories that want upstream self-service campaign production & brand guardrails without losing DAM governance.
- **CE Components Selected (Verified):** `apps/api/app/api/v1/endpoints/campaigns.py`, `batch.py`, `scenes.py`, `reviews.py`, `engines/campaign/*`.
- **Integration Boundary:** Sidecar creation workspace pulling approved logos/photos from Buyer DAM into `MediaAsset`, executing Campaign Factory / CSV Batch jobs, and writing approved SVG/PNG/PDF/WebM deliverables back via DAM asset-upload webhook.
- **Data Migration & Storage:** Implement an S3/Azure Blob adapter implementing the `resolve_safe_storage_path` contract in `app/core/storage_security.py` so cloud object keys replace local filesystem directories.
- **Security:** Enforce buyer DAM permissions (`editor` vs `reviewer`) inside Creator Engine workspace RBAC.
- **OSS / FFmpeg Impact:** Must clear `CB-01` (LGPL FFmpeg) + `CB-03` (`av` / `opencv-python` wheel review) for cloud container distribution.
- **Estimated Integration Effort:** **6–10 engineering weeks**.

### 3. Programmable Media & Video APIs (`Cloudinary`, `Mux`, `Shotstack`)
- **Gap in Buyer Platform *(Hypothetical)*:** World-class programmatic CDN/transcoding pipelines lacking an interactive BrandDNA-governed SceneGraph editor & Campaign DAG UI for marketing teams.
- **CE Components Selected (Verified):** `apps/studio` frontend + `@creator-engine/scene-engine` + `engines/quality/brand_dna.py` + `engines/campaign/workflow_engine.py`.
- **Integration Boundary:** Buyer treats Creator Engine as the **upstream creative authoring & governance layer**; `SceneGraph v1.0` JSON (`layers`, `$dna.*` tokens, `aspectRatio` presets) compiles into buyer's native transformation URLs or JSON render payloads (`creative_renderer.py` becomes an adapter target).
- **OSS / FFmpeg Impact:** **Major advantage** — delegating heavy final video transcodes to buyer's own licensed CDN/transcoder bypasses local FFmpeg/H.264 licensing concerns almost completely!
- **Estimated Integration Effort:** **4–8 engineering weeks**.

### 4. AI Visual Editors (`Photoroom`, `Pixlr / Inmagine`)
- **Gap in Buyer Platform *(Hypothetical)*:** Best-in-class single-image AI background removal / product staging, needing structured multi-ratio marketing layouts (`1:1`, `9:16`, `16:9`, `4:5`), CSV catalog variation, and BrandDNA locking.
- **CE Components Selected (Verified):** `engines/reflow/reflow_solver.py`, `engines/campaign/batch_engine.py`, `engines/quality/brand_dna.py`, `packages/scene-engine`.
- **Integration Boundary:** Buyer's cutout PNG API feeds directly as a `layer.type === "image"` inside `tpl_product_launch` SceneGraph templates; Creator Engine deterministically reflows, checks WCAG/lexicon compliance, and produces batch ad bundles.
- **Estimated Integration Effort:** **3–6 engineering weeks**.

### 5. Creative Automation & Ad-Tech (`Smartly.io`, `Celtra`, `Storyteq`, `Channable`, `Abyssale`)
- **Gap in Buyer Platform *(Hypothetical)*:** Need deterministic pre-publish BrandDNA guardrails, auditable scene versioning (`SceneRevision` + SHA-256 content hashes), or flexible BYOK/local Ollama copy pipelines for privacy-sensitive advertisers.
- **CE Components Selected (Verified):** `engines/quality/brand_dna.py`, `engines/intelligence/provider_registry.py`, `engines/campaign/workflow_engine.py`, `/api/v1/writing`, `/api/v1/batch`.
- **Integration Boundary:** Headless microservice mode exposing `validate_brand_dna`, `evaluate_scene_quality`, and `execute_batch_generation` behind buyer queue workers (`Celery` / `Temporal` / `SQS`).
- **Estimated Integration Effort:** **5–8 engineering weeks**.

### 6. Marketing Automation & Enterprise DXP (`HubSpot`, `Sitecore`, `Acquia`, `Optimizely`, `Wedia`)
- **Gap in Buyer Platform *(Hypothetical)*:** Strong campaign calendars, CRM/CMS, and approval flows; fragmented external graphic/video asset creation.
- **CE Components Selected (Verified):** Complete unified platform (`apps/studio` + `apps/api` + `engines/*`) embedded as native Content Hub / CMP Studio extension.
- **Security & Scale Requirements:** Multi-region PostgreSQL, S3 object storage, horizontal worker split (`apps/worker` scaling independently from FastAPI), OIDC SSO, and full `CB-01..CB-07` closure before SaaS multi-tenant launch.
- **Estimated Integration Effort:** **8–12 engineering weeks**.

### 7. Digital Agencies & White-Label SaaS (`Vendasta`, `GoHighLevel`, `Brandtech Group`, `Media.Monks`)
- **Gap in Buyer Platform *(Hypothetical)*:** Need an owned, un-metered creative production engine customizable per client sub-account (`DEFAULT_WHITE_LABEL_CONFIG`) without paying per-seat third-party SaaS licensing.
- **CE Components Selected (Verified):** `packages/shared-contracts` white-label config, multi-workspace `/api/v1/workspaces`, `Campaign Factory`, `Audio Studio` (WAV), `Video Studio` (WebM), `Review Studio`.
- **Integration Boundary:** Deploy clean-room containers inside buyer VPC; brand logos/colors/domains swap via config; client accounts provision workspaces via API.
- **Estimated Integration Effort:** **3–6 engineering weeks**.

### 8. SMB Web & E-Commerce Platforms (`Wix`, `Webflow`, `Shopify`, `Cimpress`)
- **Gap in Buyer Platform *(Hypothetical)*:** Merchants build websites/logos but still export to third-party tools for social campaign graphics, seasonal promos, and multi-aspect ad kits.
- **CE Components Selected (Verified):** `Brand Studio` + `Campaign Factory` + `Batch CSV Engine` + `Writing Studio`.
- **Integration Boundary:** Automatically seed `BrandDNA v1.0` from storefront CSS colors/fonts + merchant logo; pull product catalog CSV/JSON into `BatchJob` to produce multi-channel launch packs (`PNG/SVG/PDF/WebM`).
- **Estimated Integration Effort:** **6–10 engineering weeks**.
