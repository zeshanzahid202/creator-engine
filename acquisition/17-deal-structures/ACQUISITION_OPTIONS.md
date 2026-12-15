# Creator Engine — Acquisition Transaction Structures & IP Transfer Options

**Prepared For:** UniEraX Ownership Strategy (`v1.0.0-RC.1`)  
**Legal Caveat:** Transaction frameworks below are strategic commercial options for owner planning and counsel instruction — **NOT legal advice**. Final binding Asset Purchase Agreements (APAs) require qualified M&A and IP counsel review.

---

## 1. Boundary Principle (Protecting UniEraX Parent IP)
Across all transaction structures below:
- **Excluded Parent Assets:** The **UniEraX parent brand, trademarks, corporate domains, unrelated 6 commercial products, internal AI agents, research folders, private personal/dev databases (`storage/unierax.db`, `apps/brand-studio/app.db*`), and unverified Hatch-origin legacy code (`apps/brand-studio/`)** are explicitly **excluded** from transfer.
- **Third-Party Software Exclusion:** Open-source libraries (`SBOM_RELEASE_RC1.cdx.json`) and optional external user-installed runtimes (`FFmpeg`) or external API keys (`Gemini`, `OpenAI`) remain subject to their respective upstream OSS/commercial licenses and **cannot be sold exclusively**. Only the buyer's freedom to use/modify them alongside transferred UniEraX-owned code under upstream OSS terms passes.

---

## 2. Detailed Option Comparison

### Option A: Complete Clean-Room Asset Acquisition *(Recommended Default Structure)*
Transfer full exclusive ownership of the agreed standalone Creator Engine codebase (`apps/studio/`, `apps/api/`, `apps/worker/`, `engines/`, `packages/@creator-engine/*`, `database/alembic/`, `tests/`, `scripts/`), product branding/white-label configuration, build pipelines, CycloneDX SBOMs, and handover documentation via an Asset Purchase Agreement (APA).
- **Assets Transferred:** Exclusive copyright/IP in clean-room source code (`144` core files / `24,554 LOC` verified), documentation, schema migrations, test suite, white-label UI, and dedicated product assets.
- **Assets Excluded:** UniEraX parent IP/brand, unrelated UniEraX products, quarantined `apps/brand-studio/`, GPLv3 host FFmpeg binaries (`CB-01`), protected local DBs, third-party accounts.
- **IP & Licensing Prerequisites:** Founder IP Assignment Deed (`CB-05`), LGPLv2.1+ FFmpeg substitution guide (`CB-01`), codec posture decision (`CB-02`: WebM VP9/Opus default vs buyer H.264 licensing), and Python wheel DLL audit (`CB-03`).
- **Buyer Responsibilities:** Stand up own cloud infrastructure, PostgreSQL/Redis worker tier, own LLM API keys (`GEMINI_API_KEY` / OpenAI / self-hosted Ollama), and audited LGPLv2.1+ media binaries.
- **Seller Responsibilities:** Deliver clean reproducible RC archive (`build_release_rc.py` verified), execute IP assignment & non-compete/exclusivity covenants for transferred Creator Engine modules.
- **Advantages:** Cleanest exit cleanly generating capital for UniEraX; clean legal break; most attractive structure to strategic product buyers (`Frontify`, `Bynder`, `Papirfly`, `Cloudinary`, `Vendasta`).
- **Risks:** Cannot command top strategic range until `CB-01..CB-05` are fully resolved; requires disciplined non-use of copied CE code inside excluded UniEraX lines (or explicit narrow license-back if ever needed, avoided here to preserve exclusivity).

---

### Option B: Exclusive Proprietary IP Core Acquisition *(Engine & SDK Carve-Out)*
Transfer exclusive ownership **strictly of Creator Engine's core differentiation modules** (`engines/reflow` + `packages/scene-engine` SceneGraph v1.0, `engines/quality` + `packages/brand-engine` BrandDNA v1.0 & QualityGate, `engines/campaign` Workflow DAG + BatchEngine, `engines/rendering` wrappers, and `@creator-engine/sdk`) without requiring the buyer to adopt the `apps/studio` React frontend or FastAPI app shell.
- **Assets Transferred:** Core Python engines, `@creator-engine/*` TypeScript libraries, schemas, unit/soak tests, and API contracts.
- **Assets Excluded:** Standalone UI apps (`apps/dashboard`, `apps/website`, optional `apps/studio` shell if buyer uses own React/Vue portal), parent UniEraX brand, quarantined Hatch module.
- **Advantages:** Fast technical due diligence for buyers with massive legacy portals (`Bynder`, `Frontify`, `Sitecore`, `Optimizely`, `Canto`) who only want the embeddable BrandDNA + SceneGraph + DAG engines rather than another standalone dashboard UI.
- **Risks:** Potentially lower price ceiling than complete turnkey application unless carved specifically into multiple product lines or sold at core R&D build-vs-buy parity (`$40K–$100K`).

---

### Option C: Asset Acquisition with Fixed Technical Transition Support *(Best Price Maximizer)*
Combine **Option A** (complete clean-room asset transfer) with a capped **30- to 90-day structured engineering handover and integration consulting milestone** (either folded into holdback/earnout tranche or fixed transitional services agreement — TSA).
- **Buyer Benefit:** Directly mitigates buyer integration risk (`Method D` `-10%` integration discount) by having the architect walk their team through PostgreSQL migration, Celery/ARQ batch extraction, LGPL FFmpeg CI setup, and white-label embedding into their existing portal/CRM.
- **Seller Benefit:** Unlocks the upper end of the **Base-Case to Optimistic Strategic Range (`$95K–$150K+`)** without delaying upfront closing.
- **Risks:** Founder time bandwidth commitment during post-close window; requires clear capped hours/deliverable definition (e.g., max 10–15 hrs/week or defined integration sprint milestones) so transition does not cannibalize UniEraX's core product launch.

---

### Option D: Commercial White-Label / OEM Source Licensing *(Fallback Only)*
Grant a non-exclusive or field-exclusive paid commercial source license (e.g., annual OEM license `$15K–$35K/yr` or buyout conversion option) to agency platforms (`Vendasta`, `GoHighLevel`, `SirkupAI`) or regional consultancies (`Valtech`, `Dept`) **only if an outright exclusive acquisition fails to reach reserve (`<$50K`)**.
- **Advantages:** Preserves UniEraX IP ownership while generating immediate non-dilutive validation ARR — which directly unlocks higher 3x–4x ARR exit multiples 6–12 months later on `Acquire.com` or direct M&A.
- **Risks:** **Conflicts with exclusive M&A** if sold non-exclusively without buyout/sunset clauses (any future exclusive acquirer will object to uncapped perpetual licenses granted to competitors). Must strictly use **time-bounded or buyout-convertible licenses** if exercised!

---

## 3. Recommended Deal Strategy for Founder Approval
1. **Primary Ask:** **Option C** (Complete Clean-Room Asset Transfer + capped 30-to-60 day technical integration transition) with clean fallback to **Option A** for self-sufficient engineering teams (`Cloudinary`, `Smartly.io`, `Webflow`).
2. **Fallback Bridge:** If strategic tuck-in offers fall below the owner's minimum reserve (`$50K`), pause M&A outreach and execute **2–4 targeted pilot / OEM conversion contracts (`Option D` time-limited)** to turn `$0 ARR` into verifiable revenue before re-entering acquisition talks.
