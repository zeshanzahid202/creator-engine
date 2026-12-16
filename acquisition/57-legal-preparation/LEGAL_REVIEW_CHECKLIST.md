# Creator Engine — Legal & M&A Document Preparation Checklists (`acquisition/57-legal-preparation/`)

> **CRITICAL DISCLAIMER:** These documents are **non-binding operational preparation checklists only** for founder and legal-counsel readiness. They do **NOT** constitute legal advice, binding contracts, or finalized transaction agreements. Qualified intellectual-property and corporate M&A counsel must draft and review all operative agreements prior to execution.

---

## Checklist Status Overview (12 Required Deal Instruments)

| # | Document / Schedule | Purpose in Transaction | Key Seller Protections Included | Execution Timing | Status |
| :-: | :--- | :--- | :--- | :---: | :---: |
| **1** | **Mutual Non-Disclosure Agreement (MNDA)** | Protects source code, customer lists, pricing, and deal discussions pre-LOI | Purpose limitation (`Evaluating Creator Engine Acquisition Only`), non-use clause barring reverse-engineering/competing build, `2–3 yr` confidentiality term, return/destroy covenant on walk-away | Stage 2 (Pre-Demo/Tech DD) | Checklist Ready |
| **2** | **Non-Binding Letter of Intent / Term Sheet (LOI)** | Confirms price, structure (`Option A–E`), payment mechanics, exclusivity cap, & target close date | Purchase price, cash-at-close %, max `14–21 day` exclusivity cap, explicit UniEraX exclusion, binding confidentiality/governing law ONLY (price/closing non-binding until APA) | Stage 3->4 Transition | Checklist Ready |
| **3** | **Asset Purchase Agreement (APA)** | Master operative contract transferring Creator Engine assets & IP rights | Clear "As-Is / Knowledge-Qualified" IP warranties, limitation of liability capped at purchase price actually received, simultaneous delivery-vs-payment closing condition | Stage 4 Closing | Checklist Ready |
| **4** | **Intellectual Property Assignment Deed** | Formal copyright, source-code, domain/repo, & proprietary know-how assignment (`Creator Engine` only) | Bridges founder original authorship (`CB-05`) cleanly into Buyer entity *effective ONLY upon receipt of Closing Funds* | Closing (Escrow Release) | **PRE-OUTREACH BLOCKER (`CB-05`)** |
| **5** | **Schedule A — Included Assets** | Exhaustive enumeration of what Buyer owns post-closing | Clean-room `apps/studio`, `apps/api`, `apps/worker`, `engines/*`, `packages/*`, `database/alembic/versions/*`, `tests/*`, `scripts/*`, `creator-engine-v1.0.0-RC.1` build, Product Docs/Guides | Attached to APA | Checklist Ready |
| **6** | **Schedule B — Excluded Assets *(UniEraX Firewall)*** | Explicit legal ring-fence around UniEraX parent & unrelated IP | Excludes **UniEraX** brand/entity/domains, **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, quarantined `apps/brand-studio/`, mock `apps/dashboard/`, `_backups/`, `storage/*.db`, `.env*`, personal accounts | Attached to APA | Checklist Ready |
| **7** | **Disclosure Schedule & Open-Source Notice List** | Discloses all third-party licenses, codec notices, and open items (`CB-01..07`) transparently | Incorporates `THIRD_PARTY_NOTICES.md` + CycloneDX SBOM (`358` components) + LGPL FFmpeg requirement (`MEDIA_REQUIRE_LGPL=true`), eliminating buyer fraud/breach claims post-close | Attached to APA | Checklist Ready |
| **8** | **Clean-Room & Non-Contamination Affidavit** | Verifies clean-room origin of `v1.0.0-RC.1` & quarantine of legacy `@hatch` files | Documents `0` `@hatch` references across `144` core files (`apps/brand-studio` excluded) + independent test results | Closing Pack | Checklist Ready |
| **9** | **Non-Compete / Non-Solicit Scope Check** | Defines reasonable post-sale competitive restriction without blocking UniEraX's unrelated 6 products | **CRITICAL:** Narrowly tailored to *standalone BrandDNA/SceneGraph Creative Studio products identical to Creator Engine* for `12–24 months` — **must expressly carve out Business OS, OneCity, Q-SAFE, AIX-500, and UniEraX's unrelated product roadmap!** | APA Negotiation | Checklist Ready |
| **10** | **Transition Services Agreement (TSA / Handover)** | Governs post-close onboarding engineering hours | Fixed cap (`15–40 hours` over `14–30 days`), remote async + scheduled calls, hourly consulting (`$150–$200/hr`) beyond cap, explicit exclusion of new feature builds | Closing (Option B/C) | Checklist Ready |
| **11** | **Closing Acceptance & Verification Certificate** | Records final SHA-256 verification of transferred clean-room repository & test pass | Buyer signs written confirmation within `3–5 business days` of code handover that build/pytest checksum matches `release-rc1` manifest | Closing Completion | Checklist Ready |
| **12** | **Escrow & Cross-Border Settlement Instructions** | Ties code repository unlock / IP Assignment effective release to cleared USD wire | Dual-trigger settlement instruction; zero IP transfer until funds irrevocably clear or verified escrow confirms balance | Pre-Closing Wire | Checklist Ready (`58-`) |

---

## Immediate Pre-Outreach Legal Action Item (`CB-05`)

Before sending external outreach emails, UniEraX Founder / Counsel should execute the internal **Founder-to-Transferring-Entity IP Assignment & Provenance Deed (`CB-05`)** establishing clean chain of title for original commits (`aa68e00` -> `HEAD`), clean-room authorship declarations, and formal authority to sell Creator Engine independently of UniEraX's other products.
