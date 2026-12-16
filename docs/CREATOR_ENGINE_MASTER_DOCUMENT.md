# CREATOR ENGINE — Authoritative Product Master Document (`docs/CREATOR_ENGINE_MASTER_DOCUMENT.md`)

**Version:** `Creator Engine v1.0.0-RC.1` (`Internal Release Candidate`, Frozen `2026-12-16`)  
**Owner:** UniEraX *(Standalone Build-to-Sell Technology Asset — Parent Company & Remaining Products Excluded)*  
**Development Expenditure:** **PKR 0** Additional Cash Spend (`Days 1–14`)  

> **Truth-in-Documentation Rule:** Verified present capabilities (`VERIFIED`) are strictly separated from unimplemented roadmap features (`PLANNED / NOT IMPLEMENTED`). Zero invented traction, customers, or patent claims appear below.

---

## 1. Product Identity, Mission, Vision & Commercial Model
- **Product Identity:** Creator Engine — standalone, brand-governed creative automation software platform (`@creator-engine/*` + `apps/studio` + `apps/api` + `engines/*`). White-label rebrandable via `DEFAULT_WHITE_LABEL_CONFIG`.
- **Mission:** Provide technical buyers (`DAM`, `Brand Portals`, `Creative Automation`, `MarTech`, `White-Label Agencies`) with an independently owned, clean-room SceneGraph + BrandDNA + Workflow DAG production engine eliminating per-seat external render SaaS dependencies.
- **Vision *(Long-Term Product Expansion)*:** Extend the clean-room core (`v1.0.0-RC.1`) with distributed Redis/Celery workers, interactive `Smart Clipping` & pixel-brush `Image Studio` tabs inside `apps/studio`, cloud object storage adapters (`S3/GCS`), and buyer-integrated AI media/publishing channels.
- **Commercial Business Model:** **Build-to-Sell** exclusive acquisition of Creator Engine's software source, schemas, SDK, docs, and proprietary IP (`Schedule A`), generating founder liquidity for **UniEraX** and its remaining six independent products (`Schedule B` excluded).
- **Target Acquirers:** International Enterprise Brand Portals (`Frontify`, `Papirfly`), Cloud DAM Leaders (`Bynder`, `Canto`), Programmable Media APIs (`Cloudinary`, `Mux`), Creative Automation (`Smartly.io`, `Photoroom`, `Channable`), MarTech/DXPs (`HubSpot`, `Acquia`), and Agency White-Label Platforms (`Vendasta`, `Brandtech Group`).

---

## 2. Verified Studio Inventory Summary (`9` Live Clean-Room / `3` Partial / `3` Not Implemented)
- **Fully Functional (`9` in `apps/studio`):** `Design Studio` (`SVG/PNG/JPEG/PDF`), `Brand Studio` (`BrandDNA v1.0`), `Campaign Studio` (`Campaign Factory`), `Writing Studio`, `Asset Library`, `Video Studio` (`WebM VP9/Opus`, `CB-01` LGPL runtime req.), `Audio Studio` (`WAV` + 64-bin waveforms), `AI Automation Studio` (`Workflow DAG` + `Batch CSV`), `Collaboration & Review Studio` (5-role RBAC + approvals).
- **Partially Functional (`3`):** `Image Studio` (OpenCV/PIL backend ops without pixel-brush UI), `Smart Clipping Studio` (RBAC-hardened `/api/v1/clipping/*` backend exists; legacy UI un-unified in `apps/dashboard`), `Creator Analytics` (`UsageEvent` server metrics vs legacy static charts).
- **Not Implemented (`3` — Excluded from Current Capabilities):** `AI Video Studio` (text-to-video diffusion), `Animation Studio` (keyframes/Lottie), `Publishing Studio` (`MultiPublishing.jsx` is mock UI without live social OAuth APIs).

---

## 3. Architecture, Core Engines & Technology Stack
- **Clean-Room Repository Footprint:** **`148` core files · `24,740 LOC`** (`Python 19,485`, `TSX/TS 3,679`, `SQL 628`, `JS/CSS/HTML/scripts 948`).
- **Frontend Stack:** React `18.3.1`, TypeScript `5.9.3`, Vite `6.4.6` (`apps/studio` bundled in `4` lazy chunks, `169.02 kB` main entry), plus monorepo packages `@creator-engine/{shared-contracts,scene-engine,brand-engine,sdk}`.
- **Backend & Persistence Stack:** Python `3.14.5`, FastAPI `0.163.1` (**`80` OpenAPI paths / `92` HTTP operations**), SQLAlchemy `2.1.9` async, Alembic `1.20.1` (**`38` ORM tables / `39` SQLite runtime tables** across migrations `0001..0003`), PostgreSQL-compatible dialect + embedded SQLite WAL mode.
- **Five Core Engines (`engines/*`):**
  1. **`SceneGraph v1.0` & 5-Stage Reflow (`engines/reflow/`, `packages/scene-engine`):** Python/TS schema parity, affine transforms, `$dna.*` token bindings, `PLATFORM_SAFE_ZONES`, SHA-256 scene hashing, undo/version restoration across `1:1`, `9:16`, `16:9`, `4:5`.
  2. **`BrandDNA v1.0` & Explainable `QualityGate` (`engines/quality/`, `packages/brand-engine`):** Machine-readable semantic palette, WCAG contrast calculation, lexical `restrictedWords` & `maxHeadlineWords` checks, safe-zone collision detection, automated remediation endpoints.
  3. **Creative Production Engine (`engines/campaign/`):** Stateful 7-step `WorkflowRun` DAG (`retry-from-step`, cancel) + CSV/JSON `BatchJob`/`BatchItem` substitution + `Campaign Factory` orchestrating Brief -> Copy -> Multi-Ratio Scenes -> QualityGate -> Review -> ZIP bundle.
  4. **AI Provider Architecture (`engines/intelligence/provider_registry.py`):** Unified `PROMPT_VERSION = "v1.1.0"` adapter for offline `deterministic` engine, local `Ollama` (`127.0.0.1:11434`), `BYOK` OpenAI-compatible, and Google `Gemini` — never fakes generative outputs when external LLMs are offline.
  5. **Rendering & Media Engine (`engines/rendering/`):** XML-escaped SVG, OpenCV/NumPy PNG/JPEG (`7.01 MB` traced RAM peak), pure-Python PDF 1.4, SHA-256 ZIP bundling, WAV extraction/gain/normalize/mix/64-bin waveforms, and configurable async `FFMPEG_PATH` WebM composer/reframer (`MEDIA_REQUIRE_LGPL=true`, `MEDIA_ALLOW_GPL_CODECS=false`).
- **Security Architecture (`app/core/`):** RFC-9106 **Argon2id** (`m=65536`), HS256/512 JWT + DB `RevokedToken`, server-side 5-role workspace RBAC across all resources, `realpath` traversal containment blocking executables/SVG uploads, `0` npm vulns, `0` git secret hits (`SEC-01..05` multi-node hardening items documented).

---

## 4. Installation, Benchmarks, IP, Licensing & Commercial Summary
- **Independent Clean-Checkout Install (`2026-12-16`):** Clean `448`-file package extracted, migrated (`39` tables, `10.18s`), booted (`13.53s`), ran Campaigns/Batch/Writing + warm restart project recovery (`11.28s`) in **`56.93s` total** on Windows 11 i5-8350U `8 GB` RAM (`$0` infra cost; self-hosted cloud baseline `$24–$48/mo` DigitalOcean). Linux/container CI unverified on bare metal locally (`PKR 0` workstation constraint).
- **14-Day Provenance & Clean-Room Isolation:** Quarantined `apps/brand-studio/` (`@hatch`, `21` files) and legacy `apps/dashboard/` (`58` files w/ `apps/website`) are cleanly separated. `SBOM_RELEASE_RC1.cdx.json` indexes **`358` components**.
- **Commercial Reality & Valuation (`$0 ARR`):** **`0` paying users, `0` outbound messages sent, `0` replies, `0` offers**. Valuation ranges (`USD`, non-guaranteed, owner authority): `$10K–$25K` un-cleared distressed | `$35K–$65K` conservative clean | **`$75K–$140K` base strategic** (`$125K` Option C ask / `$85K` Option B carve-out / `$50K` floor) | `$150K–$275K+` contingent on pilots.
- **Open Blockers Preventing Immediate Closing (`P0`):** `CB-05` Signed Founder IP Assignment Deed, `CB-01/02` Buyer LGPL FFmpeg CI proof & codec patent counsel review, `CB-03` Python media wheel DLL notice review, `0` outbound domain DNS / pilot launch.
