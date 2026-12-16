# Creator Engine — International Payment Research & Settlement Architecture (`docs/INTERNATIONAL_PAYMENT_RESEARCH.md`)

**Research Date:** **2026-12-16** *(Live verification via `escrow.com`, `sbp.org.pk` EPD Circular Letter No. 07, and cross-border platform policies)*  
**Seller Jurisdiction:** Pakistan · **Transaction Scope:** `$50,000 – $140,000+` USD Software & IP Acquisition  
**Operational Rule:** Zero accounts opened, zero fees paid, and zero payments initiated during Day 13.

---

## 1. Comparative Payment Rail Assessment (`Pakistan Seller -> International Buyer`)

| Payment Mechanism | Eligibility for PK Software/IP Exit (`$50K–$140K+`) | Verified Operational Requirements & Currency/Fee Structure (`2026-12-16`) | Verdict & Risk Caveats |
| :--- | :---: | :--- | :--- |
| **1. Regulated Online Escrow (`Escrow.com`)** | **Eligible *(Conditional on KYC & Bank Match)*** | • Pakistan is **NOT** on Escrow.com's banned jurisdictions list; allows valid Pakistani bank payouts.<br>• **Mandatory Controls:** Escrow profile legal name **must strictly match** receiving bank account name (disallows unverified wallets/third-party proxies); Wire Transfer mandatory above `$5,000`.<br>• **Published Fees (`$25K–$100K` tier):** Typically **`~0.89% – 1.5%+`** percentage tier (verify exact figure via official Fee Calculator at deal time) + `$25` international wire fee + `$10` USD disbursement fee.<br>• **Milestones:** Buyer must **fully fund** active phase/transaction upfront before code handover. | **Viable Neutral Digital Escrow**, provided Seller completes corporate KYC verification and pre-confirms with their Pakistani bank FX desk that incoming Escrow.com SWIFT wires map cleanly under SBP IT/IP codes. |
| **2. Counsel Trust / International Law Firm Escrow** | **Eligible *(High Institutional Fit)*** | • Buyer wires USD Closing Funds to mutually appointed US/UK/international M&A counsel client trust account (`IOLTA` / regulated trust).<br>• Counsel releases **SWIFT Wire** directly to Seller's verified Pakistan corporate bank once SHA-256 package + `CB-05` Deed verify.<br>• Fees: Legal hourly/escrow admin fee (`negotiable in transaction costs`). | **Recommended Neutral Structure** for corporate/PE buyers (`Frontify`, `Bynder`, `Channable`, etc.) preferring traditional M&A closing mechanics. |
| **3. Direct Corporate International Bank Wire (`SWIFT` + SBP Compliance)** | **Primary Settlement Rail** | • Settlement directly in **USD** via correspondent SWIFT (`Citibank`/`JPMorgan`/etc.) into Seller's Pakistani corporate/IT export bank account.<br>• **SBP Reforms (`EPD Circular Letter No. 07`):** Per-transaction Form "R" abolished for properly declared IT export accounts (replaced by one-time bank declaration + purpose code tagging); Form "R" / IRV formal reporting threshold raised **above `US$ 25,000`**; **1-working-day bank settlement SLA**; up to **`50%` USD retention in ESFCA** permitted for IT exporters.<br>• Produces official verifiable **`e-PRC`**. | **Required Destination Rail.** Even when using Escrow.com or Counsel Escrow, final payout lands via international SWIFT wire—pre-clear signed APA + Invoice + bank FX tagging **before** Buyer dispatches wire! |
| **4. Milestone-Based Staged Payments** | **Eligible *(Option D)*** | • E.g., `85%` on Escrow closing delivery + `15%` upon objective 30-day Buyer CI/Postgres verification (both tranches **pre-funded in Escrow** or backed by bank irrevocable schedule). | **Safe ONLY when milestones are pre-funded & purely objective technical gates** — never revenue earn-outs. |
| **5. `Wise Business` / `Payoneer`** | **Restricted / Unsuitable for Main Close** | • `Wise Business` does not offer direct Pakistan-resident entity receiving account details (`2025–2026`).<br>• `Payoneer` carries `1%–3%+` FX/withdrawal fees and heightened AML freeze risk on `$50K–$140K` single IP lump sums without direct Form "R" M&A simplicity. | **Do NOT use** for primary closing settlement. |

---

## 2. Eleven-Step Payment Security Architecture (Day 13 Section 15)

Never rely on payment screenshots or unverified email confirmations. Settlement follows this binding order:
1. **Verify Buyer & Seller Identities** (`BUYER_VERIFICATION_REPORT.md`, `Gates V1–V3`).
2. **Execute Confidentiality Arrangements** (signed Mutual NDA prior to code inspection).
3. **Complete Agreed Due Diligence** (Levels 1–3 staged access; `MASTER_INDEX.md`).
4. **Finalize Reviewed Acquisition Documents** (Counsel-approved APA, IP Assignment Deed, Schedule A/B, Technical Acceptance).
5. **Confirm Payment & Escrow Arrangements** (verify Escrow/Law-Firm Trust KYC & Pakistani bank SWIFT Form "R"/FX acceptance upfront).
6. **Verify Funding Inside Authorized Institution** (Escrow portal verified "Funded" OR bank-confirmed settled wire — **no screenshots**).
7. **Seal Approved Release Package** (verify `RELEASE_MANIFEST.json` & `CHECKSUMS.sha256` against agreed commit).
8. **Deliver Assets Through Controlled Vault** (time-logged transfer under executed APA conditions).
9. **Complete Objective Technical Acceptance** (`docs/FINAL_TECHNICAL_ACCEPTANCE.md` within `3–5` bus. days).
10. **Execute Payment Settlement & Conditional IP Release** (Escrow releases USD SWIFT wire; IP Assignment Deed takes legal effect upon bank credit & `e-PRC`).
11. **Confirm Formal Closure** (Transition Services onboarding starts; clean access cutoff on non-sold UniEraX infra).
