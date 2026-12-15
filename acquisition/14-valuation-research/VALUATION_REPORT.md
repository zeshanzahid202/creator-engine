# Creator Engine — Multi-Method Acquisition Valuation & Pricing Strategy Report

**Prepared For:** UniEraX Ownership Review (`v1.0.0-RC.1`)  
**Evaluation Date:** 2026-12-15  
**Currency:** USD (`PKR 0` external appraisal spend)  
**Critical Disclaimer:** This report is an evidence-based financial and engineering valuation model prepared for owner decision-making. **It is NOT a certified third-party M&A appraisal, fairness opinion, or guaranteed sale price.** Because Creator Engine currently has **$0 ARR, zero external paying users, and five open commercial distribution/IP legal blockers (`CB-01..CB-05`)**, an institutional acquirer will not close until those legal gates are cleared.

---

## 1. Executive Valuation Conclusion

1. **Current As-Is Marketplace Value (`Pre-Revenue`, `Pre-Clearance`):** **$10,000 – $25,000** on public self-serve marketplaces (Flippa starter-code ceiling), where pre-revenue apps with unresolved third-party licenses sell at `75%–90%` discounts to build cost.
2. **Post-Clearance Direct Strategic Asset Value (Recommended Path after clearing `CB-01..CB-05`):**
   - **Conservative Range:** **$35,000 – $65,000** *(verified IP tuck-in)*
   - **Base-Case Strategic Asset Range:** **$75,000 – $140,000** *(direct MarTech/DAM/agency-tech build-vs-buy accelerator)*
   - **Optimistic Strategic Range:** **$150,000 – $275,000+** *(ONLY if UniEraX secures 3–5 paying beta/pilot agency/API customers + clears `CB-01..CB-05` + includes founder technical transition)*
3. **Why $1M–$200M Headline Deals Are NOT Direct Comparables:** Multi-million exits (`AdCreative.ai` at `$38.7M`, `NewsWhip` at `$55M+`, `Brandfolder` at `$155M`, `Weavy` at `~$200M`, `Affinity` at `~$380M`) involved either established multi-million ARR, tens of thousands of active users, or scarce Tier-1 AI research teams. Treating them as direct benchmarks for a pre-revenue single-repo asset would be analytically dishonest.

---

## 2. Method A: Engineering Replacement Cost (`Cost-to-Duplicate`)

Measured strictly against the **actual verified clean-room repository footprint (`144` core code files = `24,554 LOC` across `apps/studio`, `apps/api`, `apps/worker`, `engines/`, `packages/`, `database/`, `tests/`, `scripts/`)**, excluding quarantined `apps/brand-studio/`, documentation, and generated artifacts:

| Workstream | Verified Scope in Repo | Estimated Senior/Mid Eng Hours | Blended Mid-Market Rate ($60–$95/hr)* | US/EU Tier-1 Contractor Rate ($120–$160/hr)* |
| :--- | :--- | :---: | :---: | :---: |
| **SceneGraph v1.0 & Deterministic Reflow Engine** | `engines/reflow/` + `packages/scene-engine` (Python/TS parity, ops, undo/migration, 4-ratio solver) | `240 – 300 hrs` | `$14,400 – $28,500` | `$28,800 – $48,000` |
| **BrandDNA v1.0 & Explainable QualityGate** | `engines/quality/` + `packages/brand-engine` (`QG-01..06`, WCAG, auto-fixers, versioning) | `140 – 180 hrs` | `$8,400 – $17,100` | `$16,800 – $28,800` |
| **Workflow DAG, Batch CSV & Campaign Factory** | `engines/campaign/` + `apps/worker/` (7-step DAG, retries, CSV substitution, ZIP manifests) | `180 – 230 hrs` | `$10,800 – $21,850` | `$21,600 – $36,800` |
| **Rendering, Audio & Multi-Track Video Composer** | `engines/rendering/` + `video_composer.py` + `audio_processor.py` (SVG/PNG/JPEG/PDF/WAV/WebM) | `200 – 260 hrs` | `$12,000 – $24,700` | `$24,000 – $41,600` |
| **FastAPI Backend, Auth Security & 39-Table Schema** | `apps/api/` + `database/alembic/` (`Argon2id`, RBAC, traversal safety, `AI provider_registry`) | `220 – 280 hrs` | `$13,200 – $26,600` | `$26,400 – $44,800` |
| **Clean-Room Studio UI & White-Label Contracts** | `apps/studio/` (`2,805 LOC`) + `@creator-engine/{shared-contracts,sdk}` + `Ctrl+K`, themes | `220 – 280 hrs` | `$13,200 – $26,600` | `$26,400 – $44,800` |
| **Automated QA, Benchmarks, SBOM & Handover Docs** | `tests/` (`3,434 LOC`, `48 pytest`, `93` JS runner), CycloneDX SBOMs, Data Room | `120 – 160 hrs` | `$7,200 – $15,200` | `$14,400 – $25,600` |
| **TOTAL REPLACEMENT COST** | **`144` core files / `24,554 LOC` verified** | **`1,320 – 1,690 hrs`** | **`$79,200 – $160,550`** | **`$158,400 – $270,400`** |

*\*Important Distinction:* **Replacement Cost ≠ Market Value.** An acquirer will NOT pay 100% of Tier-1 agency cost for unproven pre-revenue code; buyers evaluate build cost mainly as a ceiling for their internal build-vs-buy trade-off (`Method B`) before applying execution risk discounts (`Method D`).

---

## 3. Method B: Strategic Buyer Value (`Build-vs-Buy Time-to-Market`)

For a mid-sized DAM, Brand Portal, Agency CRM, or MarTech vendor (e.g., `Frontify`, `Papirfly`, `Vendasta`, `Abyssale`, `Storyteq`, `Bannerflow`, `Shotstack`) needing interactive BrandDNA governance + SceneGraph layout/batch infrastructure:
- **Internal Team Opportunity Cost:** Assembling 3 senior engineers (Frontend Canvas/TS, Python Backend/FastAPI, Media/FFmpeg/OpenCV) + PM/QA time typically consumes **4 to 6 months** before reaching an integration-tested `v1.0.0-RC.1` equivalent — representing **$120,000 – $250,000** in internal payroll/overhead plus 2 quarters of delayed revenue.
- **White-Label API Cost Avoidance:** Agencies/platforms spending $150–$2,000/month across fragmented render APIs (`Bannerbear`, `Creatomate`, `Jasper`) gain permanent zero-credit-tax source ownership (`DEFAULT_WHITE_LABEL_CONFIG`), worth **$18,000 – $72,000+** over 3 years for multi-client deployments (explicit assumption; excludes hosting compute & LLM token pass-through).

---

## 4. Method C: Comparable Transactions Adjustment

| Reference Anchor | Observed Market Range / Fact | Adjustment Applied for Creator Engine |
| :--- | :--- | :--- |
| **Flippa Pre-Revenue Codebase Ceiling** | `$2,000 – $20,000` (starter code/MVPs with no traction) | **Upward engineering adjustment (+2x to +4x)** for Creator Engine's deeper `24.5K LOC` modular engine architecture, 48-test suite, CycloneDX SBOM, and clean-room IP hygiene — **ONLY if sold directly to strategic buyers, not retail Flippa auctions**. |
| **Small Tactical Tool Acquisitions** *(e.g., `Photoroom / GenerateBanners`, May 2025; `Smartly / Viralspace.ai`; `Webflow / Vidoso.ai`)* | Undisclosed private tuck-ins (typically sub-`$1M` to low single-digit `$M` when early-stage, *not verifiable without SEC disclosures*) | **Steep downward discount (`-80% to -95%`)** vs venture-backed/revenue tools because Creator Engine currently lacks production user telemetry, ARR, and brand distribution. |
| **Scaled SaaS & Acqui-Hires** *(`Appier/AdCreative` $38.7M, `Figma/Weavy` ~$200M, `Brandfolder` $155M)* | `$38.7M – $380M+` | **Excluded from price calculation** — multi-million ARR and scarce elite research teams invalidate direct ratio comparison. |

---

## 5. Method D: Risk-Adjusted Asset Valuation (`Sunk Cost & Strategic Midpoint Minus Discounts`)

Starting from the conservative blended replacement baseline (**`$100,000 – $150,000`** credible build value), apply explicit due-diligence risk haircuts:

| Risk Factor | Current Status (`2026-12-15`) | Current Discount Applied | Post-Remediation Discount *(after clearing `CB-01..05`)* |
| :--- | :--- | :---: | :---: |
| **Zero Revenue & Unproven GTM ($0 ARR)** | Pre-revenue / zero paying customers | `-35%` | `-35%` *(drops to `-10%` if 3–5 pilots convert)* |
| **Open Licensing/Legal Gates (`CB-01..CB-05`)** | Host GPLv3 FFmpeg, codec stance, DLL review, missing IP deed | `-35%` *(deal-blocker for many corporates)* | `0%` *(resolved prior to buyer signing)* |
| **Buyer Integration & Worker Scaling Cost** | Sync batch/video loops need Redis/Celery at high concurrency | `-10%` | `-10%` |
| **Net Cumulative Risk Adjustment** | — | **`~-62%` multiplicative / `-80%` distress** | **`~-41.5%` pre-revenue clean IP** |
| **Implied Risk-Adjusted Fair Asset Range** | — | **`$20,000 – $45,000` (un-cleared)** | **`$60,000 – $95,000` Base (`$75K–$140K` w/ strategic urgency)** |

---

## 6. Method E: Conservative Buyer Commercial Scenarios (Hypothetical Applications Only)
*(Note: Potential buyer ROI below does NOT represent existing Creator Engine revenue.)*
1. **Agency CRM / White-Label Bundle Scenario:** A platform with 500–2,000 SMB agency accounts bundles BrandDNA + Campaign Studio at $19–$29/mo add-on. Even modest **5% attach rate (25–100 accounts)** yields ~$5,700–$34,800/yr gross software margin — recovering a `$75K–$110K` IP purchase in ~2–3 years *if* integrated cleanly into their billing/UI.
2. **DAM / Brand Portal Upsell Scenario:** A mid-market DAM vendor (`Frontify`/`Canto`/`Papirfly` peer) embeds Creator Engine's `SceneGraph` + `QualityGate` as an automated compliance & variant module across 20 enterprise contracts at +$5,000/yr/contract (`$100K/yr` incremental ARR potential), justifying a `$100K–$200K` build-vs-buy tuck-in *after* `CB-01..CB-05` clearance.

---

## 7. Acquisition Pricing Strategy & Marketplace Eligibility (Sections 9 & 14)

### Pricing Schedule for Owner Approval (Post-`CB-01..CB-05` Clearance)
| Pricing Tier | USD Range | Methodology & Assumptions | Confidence |
| :--- | :---: | :--- | :---: |
| **As-Is Pre-Clearance Floor** *(Do NOT sell here unless urgent cash exit)* | **$10,000 – $25,000** | Flippa unmonetized code ceiling + buyer legal friction discount (`CB-01..05` open). | Medium-High |
| **Conservative Direct Asset Range** | **$35,000 – $65,000** | `Method D` risk-adjusted clean codebase value after `CB-01..CB-05` clearance, $0 ARR. | Medium |
| **Base-Case Strategic Asset Range** | **$75,000 – $140,000** | `Method A/B` blended build-vs-buy value to Tier-A/B/C strategic buyer saving 4–6 months engineering. | Medium |
| **Optimistic Strategic Range** *(Conditional on Validation)* | **$150,000 – $275,000+** | Requires `CB-01..CB-05` cleared **plus** 3–5 verified beta/pilot revenue customers & 60-day transition support. | Low-Medium *(contingent)* |
| **Recommended Initial Asking Anchor** *(Owner Approval Req.)* | **$125,000** *(after `CB-01..05`)* | Leaves negotiation headroom above the `$75K–$140K` base strategic band. *(Hold outreach until `CB-01..CB-05` closed!)* | — |
| **Recommended Negotiation Range** | **$75,000 – $125,000** | Realistic bilateral range with technical asset + 30–60 day handover support. | — |
| **Proposed Owner-Review Minimum Acceptable** | **$50,000** *(cash clean-IP buyout)* | Below `$50K`, UniEraX is generally better served retaining IP to generate early B2B agency ARR first (`>3x ARR`). | Owner Decision |

**Factors Increasing Valuation:** (1) Closing `CB-01..CB-05` (LGPL FFmpeg swap + signed IP Deed), (2) Adding **even $1,000–$3,000 MRR** across 3–5 agency/API customers (unlocking `Acquire.com` & 3x–4x SaaS multiples vs zero-revenue caps), (3) Celery/Redis async worker migration, (4) Validated benchmark video against `Bannerbear`/`Creatomate`.  
**Factors Decreasing Valuation:** Approaching buyers with open `CB-01` GPLv3 binary / missing IP deed; zero real-world user feedback; listing passively on low-ticket marketplaces while `$0 ARR`.

### Acquisition Marketplace Evaluation (Section 14)

| Platform / Channel | Pre-Revenue / Code-Only Eligibility | Fee Structure (2025–2026 Verified) | Buyer Profile & Fit Verdict |
| :--- | :---: | :--- | :--- |
| **Direct Strategic Outreach (Tier A/B/C)** | **Yes** *(technology / IP tuck-in)* | **0% broker commission** (`PKR 0` upfront) | **RECOMMENDED CHANNEL.** Targets DAM, CMP, Creative Automation & Agency CRM buyers valuing clean-room R&D time-savings over historic MRR. |
| **Flippa** (`flippa.com`) | **Yes** *(Starter Sites / Unmonetized Assets)* | **~$29+ upfront listing** + **5%–10% success fee** | Mixed pool skewing toward hobbyists/small flippers (`$2K–$20K` ceiling pre-revenue). Avoid as primary channel for deep B2B IP. |
| **Acquire.com** (`acquire.com`) | **Discouraged / Frequently Rejected** *(favors verified MRR)* | **$25–$100/mo listing** + **6%–8% closing fee** | High-quality funded operators & micro-PE — **viable ONLY after adding verified Stripe MRR (`CB` + traction upgrade)**. |
| **Empire Flippers** | **Ineligible** (`$24K/yr` net profit minimum) | 15% / 8% / 2.5% tiered success fee (`$10K` min) | Disqualified pre-revenue. |
| **Quiet Light / FE International** | **Strictly Ineligible** (requires historical MRR/EBITDA; FE Intl `$1M–$100M+`) | Success-fee brokerage (no upfront) | Disqualified pre-revenue / small asset scale. |
| **Tiny Ltd / SureSwift / Boopos** | **Ineligible** (direct HoldCos/lenders require proven cash flow / ARR) | N/A | Only viable post-traction (`$500K+` ARR for SaaS.group/SureSwift). |
