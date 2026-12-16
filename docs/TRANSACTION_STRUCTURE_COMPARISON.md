# Creator Engine — Transaction Structure Comparison (`docs/TRANSACTION_STRUCTURE_COMPARISON.md`)

**Prepared:** 2026-12-16 (`PKR 0` Legal Drafting Support Phase)  
**Scope:** Structured evaluation of **Options A–E** (Section 9) protecting **UniEraX's** corporate independence while maximizing buyer confidence and closing velocity.

---

## Side-by-Side Comparison (`Option A – Option E`)

| Dimension | Option A: Complete Asset Purchase *(Bare)* | Option B: Exclusive Tech Carve-Out *(Core Engines)* | Option C: Acquisition With Transition Support *(RECOMMENDED)* | Option D: Milestone-Based Transaction | Option E: Non-Exclusive Licensing *(Fallback Only)* |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Ownership Implications** | Buyer owns `100%` exclusive Schedule A assets; Seller retains `0` ongoing Creator Engine IP rights. | Buyer owns exclusive IP ONLY in specified engines (`SceneGraph`, `BrandDNA`, `Campaign DAG`, SDK); Seller keeps excluded UI/unrelated IP. | Buyer owns `100%` exclusive Schedule A assets (`apps/studio` + `apps/api` + `engines` + `packages` + docs). | Full IP transfers ONLY upon final milestone release (or Step 1 escrow + Step 2 acceptance). | Seller retains IP ownership; Buyer receives capped internal white-label / OEM runtime rights. |
| **Payment Arrangements** | `100%` cash wire / escrow release at Closing (`Ask $55K–$75K`, `Floor $50K`). | `100%` upfront (or `85% / 15%`) via SWIFT/escrow (`Ask $85K`, range `$55K–$85K`). | `85%–100%` cash Closing + optional `15%` 30d CI verification (`Ask $125K`, range `$75K–$140K`). | Split funding inside funded Escrow (`50%–70%` delivery + `30%–50%` acceptance) — **NO revenue earn-outs**. | Upfront annual/perpetual license (`$25K–$45K` or `$15K–$25K/yr`) prior to repo key issue. |
| **Seller Responsibilities** | Deliver SHA-256 archive + `CB-05` IP Deed + docs; minimal `5h/7d` Q&A. | Isolate & document core engine interfaces + `15h/14d` engineering walkthrough. | Clean delivery + `CB-05` + `30–40 hrs` structured remote onboarding over `30 days`. | Deliver milestone test artifacts cleanly within fixed calendar SLA (`<= 30 days`). | Provide clean SDK/container documentation + defined bug patches during license term. |
| **Buyer Responsibilities** | Inspect checksums (`3–5d`), supply LGPL FFmpeg CI, self-onboard. | Integrate engines into buyer's own host auth/UI/storage architecture. | Fund escrow, verify acceptance criteria (`5d`), rebrand UI (`DEFAULT_WHITE_LABEL_CONFIG`), maintain post-close. | Inspect & sign off objective milestone criteria promptly (`<= 5 business days` deemed acceptance). | Comply with white-label field restrictions, fee schedule, and non-redistribution limits. |
| **Third-Party Licensing** | `CB-01..03` (LGPL FFmpeg + wheel DLLs + WebM defaults) disclosed in Schedule. | Lighter if buyer already operates licensed CDN/transcoding (`Cloudinary`/`Mux` fit). | Full SBOM (`358` comps) + `THIRD_PARTY_NOTICES` + LGPL CI verification runbook. | Milestone 1 may verify buyer LGPL container boot cleanly. | License warranties remain limited to Seller's clean-room layer; buyer owns runtime stack compliance. |
| **Commercial Pros / Cons** | Cleanest legal break, **but** lower willingness-to-pay (`$50K–$75K`) due to zero onboarding safety net. | Focused value (`$55K–$85K`) for API/DAM leaders; leaves legacy UI out of scope. | **Highest realized value (`$75K–$125K+`)** & lowest buyer friction for mid-market MarTech/DAM acquirers. | Bridges trust gap on first-time Pakistan->US/EU cross-border deal via funded escrow. | Preserves UniEraX upside **ONLY** if exclusive exit fails; lowers immediate capital yield and risks poisoning exclusivity if mishandled. |
| **Professional Review Required** | IP Counsel + CA Tax | IP Counsel (Scope boundaries) + CA Tax | IP Counsel + Escrow/FX Bank + CA Tax | Escrow Agreement + Objective Acceptance Lawyer Review | Commercial SaaS Licensing Lawyer + Tax |

---

## Recommendation

**Primary Structure Recommended:** **Option C (Complete Clean-Room Acquisition With Fixed-Cap Transition Support)** paired optionally with **Option D (2-Stage Funded Technical Escrow: `85%` at Closing delivery + `15%` on 30-day clean CI boot)**.  
**Strict Rule:** Reject **Option E (Non-Exclusive Licensing)** while any serious Category A–D buyer is evaluating an exclusive buyout (`Option A/B/C`).
