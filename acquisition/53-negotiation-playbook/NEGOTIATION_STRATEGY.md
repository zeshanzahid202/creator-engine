# Creator Engine — Acquisition Negotiation Strategy & Scenario Playbook (`acquisition/53-negotiation-playbook/`)

**Transaction Scope:** Complete, exclusive asset & IP transfer of **Creator Engine (`v1.0.0-RC.1`)** ONLY. Parent company **UniEraX** and all unrelated products (`Business OS`, `OneCity`, `Q-SAFE`, `AIX-500`) are strictly excluded from every negotiation.

---

## 1. Core Negotiation Principles

1. **Anchor on Engineering Time-to-Market + Clean-Room IP Integrity, Never Fantasy ARR:** Never let a buyer pull pricing down to "0 x ARR = $0" without immediately reframing around verified build-vs-buy replacement cost (`1,320–1,690` eng hrs = `$79.2K–$160.55K` mid-market / `$158.4K–$270.4K` US-EU Tier 1) and 4–6 months of product-launch acceleration.
2. **Never Negotiate Against Yourself:** State the anchor (`$125K` full package or `$85K` IP carve-out) after mutual architectural fit is established in Discovery/Demo, then pause cleanly for a written counter-offer.
3. **Never Discount Without a Concretion Concession:** Every `$10K–$15K` price step downward must trade for something concrete: shortening transition hours (`30 days -> 14 days`), switching to non-exclusive/vertical-restricted rights, dropping optional UI customization, or accelerating all-cash closing (`100%` upfront vs milestone).
4. **Hard Exclusivity Cap During LOI:** Never grant indefinite or unpaid "no-shop" exclusivity. Maximum **14–21 calendar days**, contingent on signed LOI + completed Step-1 Buyer Verification (`VERIFICATION_CHECKLIST.md`).
5. **Strictly Avoid Perpetual Unpaid Support:** All post-closing handover support must specify fixed **hour caps** (e.g., max `25–40 hours` over `14–30 days`), after which consulting bills at `$150–$200/hr`.

---

## 2. Strategic Levers & Trade Matrix

| Negotiation Variable | Founder Preference (Ideal) | Acceptable Concession Band | Red Line (Walk Away) |
| :--- | :--- | :--- | :--- |
| **Purchase Price (Full Exclusive IP)** | `$110K – $140K` (`Ask: $125K`) | `$65K – $105K` *(with scope trim)* | `< $50K` for full exclusive IP rights |
| **Payment Structure** | `100%` cash at Closing via Bank Wire / Audited Escrow | `80%` Closing + `20%` objective 30-day CI/integration gate | `< 60%` upfront or multi-year revenue earn-outs |
| **Transition Handover Support** | `20 hrs` over `14 days` remote async/calls | Up to `40 hrs` over `30 days` | Unlimited bugs/feature builds post-closing |
| **Parent Brand & Unrelated IP** | Explicit Schedule B Exclusion (`UniEraX`, `Business OS`, `OneCity`, `Q-SAFE`, `AIX-500`) | Same — zero ambiguity | Any blanket "all UniEraX/founder future creative IP" clause |
| **LOI Exclusivity Window** | `14 days` after Stage-3 DD start | `21 days` max w/ weekly milestone check-ins | `>= 45–90 days` unpaid exclusivity lockup |

---

## 3. Six Specific Negotiation Scenario Playbooks (Section 14 Scenarios A–F)

### Scenario A — Buyer Submits a Lowball Offer (`$15,000 – $30,000` "starter app" bid)
- **Diagnostic Reason:** Buyer anchors to unmonetized Flippa templates (`$5K–$20K`) and ignores depth of `SceneGraph`/`BrandDNA`/`QualityGate`/DAG/SBOM/Tests.
- **Exact Response Script:**
  > *"We appreciate the direct number. At `$20K`, acquiring exclusive worldwide IP doesn't cross UniEraX's opportunity-cost floor—rebuilding `24,554 LOC` across the SceneGraph solver, BrandDNA rule validator, Workflow DAG, clean TypeScript SDK, and 141-case test/SBOM matrix takes 3 engineers roughly 4–6 months (`$110K–$210K` US/EU cost). If your budget cap is `$30K–$45K`, we wouldn't sell exclusive ownership at that tier, though we could discuss an `Option D` limited non-exclusive OEM SDK license or keep Creator Engine internally."*
- **Concession Move:** Offer `Option D` non-exclusive OEM license at `$25K–$40K` if budget is strictly capped, preserving full IP ownership for UniEraX. Walk away politely from `< $50K` exclusive buyouts.

### Scenario B — Enterprise Buyer Stalls in Multi-Month Procurement / "Free Diligence" Drag
- **Diagnostic Reason:** Large corporate Dev/Legal drags DD for 90 days while building internally or testing features free of charge.
- **Exact Response:**
  > *"To keep internal sponsorship aligned, our data room moves in bounded windows: Stage-2 sandbox & architecture walkthrough this week, Stage-3 MNDA code inspection capped at 10 business days, and target LOI signature by `[Date]`. If your internal roadmap review is next quarter, let's pause technical code access cleanly and reconvene when M&A sponsorship is active."*
- **Protective Rule:** Never grant Stage-4 full repo clone (`55-confidential-due-diligence`) until corporate registry verification + signed MNDA + target valuation band alignment are confirmed in writing.

### Scenario C — Buyer Asks for a Non-Exclusive License Instead of Acquisition
- **Diagnostic Reason:** Buyer wants lower upfront outlay (`$15K–$35K`) without M&A board approval.
- **Tactical Handling:**
  - **Only consider after** checking if exclusivity with higher-tier Category A/C buyers is affected. Never let a `$20K` non-exclusive deal poison an exclusive `$90K–$125K` exit if you restrict the license!
  - If accepted as fallback (`Option D`): Make it **non-exclusive, non-transferable, single-product internal/white-label runtime license**, exclude ownership of source code improvements/parent IP, charge `$25K–$45K` upfront + optional annual maintenance (`$6K–$12K/yr`), or convert credit toward full exclusive buyout within 6 months.

### Scenario D — Buyer Pushes Back on Feature Gaps (`AI Video Diffusion`, `Social Auto-Posting`, `Mobile App`)
- **Diagnostic Reason:** Buyer compares Creator Engine against funded $100M suites (`Canva`, `Runway`).
- **Exact Honest Reframing:**
  > *"We deliberately documented those exclusions upfront in `PRODUCT_DEMONSTRATION_READINESS.md` so there are zero diligence surprises. We are not selling a $200M generative video model or an OAuth social scheduler—we are selling the governed **BrandDNA + SceneGraph + Batch/Workflow infrastructure** underneath (`24.5K LOC`, clean-room TypeScript SDK, zero GPL runtime lock-in). That modular foundation plugs right beside your existing AI models or distribution channels in ~4–8 weeks."*

### Scenario E — Buyer Legal Flags IP Ownership or FFmpeg / Hatch Risks (`CB-01..CB-05`)
- **Diagnostic Reason:** Standard institutional corporate legal diligence (actually a **buying signal**—companies only run deep IP checks when serious).
- **Exact Proof Package:**
  1. Show physical quarantine isolation (`apps/brand-studio` completely excluded from `creator-engine-v1.0.0-RC.1.zip` + `0` `@hatch` hits across 144 files).
  2. Provide executed Founder IP Assignment & Clean-Room Declaration (`CB-05` — **must be signed pre-outreach**).
  3. Confirm runtime FFmpeg configuration (`MEDIA_REQUIRE_LGPL=true`, WebM VP9/Opus, zero GPL binaries bundled inside deliverable package) + transparent CycloneDX `358`-component SBOM (`CB-01..CB-03`).

### Scenario F — Buyer Proposes Low Upfront Cash (`$25K`) + Aggressive 24-Month Earn-Out (`$100K` based on Future Buyer Sales)
- **Diagnostic Reason:** Buyer transfers 100% of their go-to-market execution risk onto the seller while taking full ownership of the IP on Day 1.
- **Rule:** **Treat revenue-based earn-outs as `$0` expected value** (once buyer controls roadmap, sales pricing, and bundling, seller cannot enforce ARR milestones cleanly without costly litigation).
- **Counter-Structure:**
  > *"Because UniEraX will have zero operational control over your sales team, pricing, or bundling after closing, we cannot underwrite multi-year buyer-revenue earn-outs. We can do `100%` cash at close, or `80%` cash at closing + `20%` held in escrow solely for an objective, verifiable 30-day technical acceptance test (`CI container boot + PostgreSQL schema migrate + demo export pass`)."*
