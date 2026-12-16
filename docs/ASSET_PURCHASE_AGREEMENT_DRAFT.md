# SOFTWARE ASSET PURCHASE AGREEMENT OUTLINE — **DRAFT — NOT APPROVED FOR EXECUTION** (`docs/ASSET_PURCHASE_AGREEMENT_DRAFT.md`)

> **PRELIMINARY LEGAL CHECKLIST & AGREEMENT OUTLINE — DRAFT — NOT APPROVED FOR EXECUTION.**  
> Prepared strictly as an instructional framework for engagement with qualified international M&A and Intellectual Property counsel. **Do NOT execute as a binding contract without independent legal & tax review.** Seller entity registration status and individual contracting authority must be formally evidenced prior to execution.

---

## Article-by-Article Preliminary Agreement Structure (Section 11)

### Article 1 — Transaction Parties
- **Seller:** `[SELLER VERIFIED LEGAL NAME, FORM OF ENTITY / SOLE PROPRIETORSHIP / SMC-PVT LTD, REGISTRATION NO., ADDRESS]` — *(Formal legal verification of UniEraX corporate standing and signatory authority is an explicit pre-closing condition; do not assume without registry proof).*
- **Buyer:** `[BUYER VERIFIED LEGAL NAME, COMPANY NUMBER, JURISDICTION, AUTHORIZED SIGNATORY]`

### Article 2 — Purchase and Sale (`Included Assets — Schedule A`)
- Seller agrees to sell, assign, and transfer outright all of Seller's right, title, and interest in the Creator Engine assets enumerated in `Schedule A` (`docs/FINAL_ACQUISITION_SCOPE.md`: clean-room `148` files, SDKs, engines, migrations, verified product docs, SBOMs, and Creator Engine separable identity assets), **free and clear of liens and encumbrances**.
- **Expressly Excluded Assets (`Schedule B`):** All **UniEraX** corporate ownership, equity, trademarks/domains, **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, unrelated six products, quarantined `apps/brand-studio/`, private local databases (`storage/unierax.db`, `apps/brand-studio/app.db*`), host GPL FFmpeg binaries, and personal accounts/keys.

### Article 3 — Purchase Price & Payment Terms
- **Purchase Price:** `[USD $AMOUNT — left blank unless mutually executed offer exists]`
- **Payment Mechanics:** Funded 100% into mutually agreed regulated Escrow or verified Irrevocable Bank Wire arrangement (`INTERNATIONAL_PAYMENT_RESEARCH.md` & `TRANSACTION_SECURITY_PLAN.md`) prior to final unrestricted repository key release.
- **Verification Standard:** Settlement confirmed exclusively via bank SWIFT MT103 credit / escrow portal verified clearance — **never via screenshots or unverified email PDFs**.

### Article 4 — Intellectual Property Assignment (`Schedule C`)
- Executed concurrently with Closing Settlement via formal **Intellectual Property Assignment Deed** (`IP_ASSIGNMENT_SCHEDULE.md`), transferring exclusive worldwide copyright and source-code ownership of all original Seller-authored components (`apps/studio`, `apps/api`, `apps/worker`, `engines/*`, `packages/*`).
- Assignment becomes legally effective **solely upon irrevocable clearance of the Closing Payment**.
- Buyer agrees to remove residual `"UniEraX"` string references in config/UI within **`[14–30]` days** post-Closing.

### Article 5 — Third-Party Dependencies & Open-Source Disclosures
- All third-party libraries (`358`-component `SBOM_RELEASE_RC1.cdx.json`) remain governed by their upstream licenses (`THIRD_PARTY_NOTICES.md`), **excluded** from Seller copyright assignment.
- Buyer explicitly acknowledges pre-closing disclosures covering `CB-01` (supplying clean LGPL FFmpeg in production), `CB-02` (H.264/HEVC/AAC codec patents vs WebM VP9/Opus defaults), `CB-03` (Python wheel bundled DLL notices), and `CB-06` (`jszip` MIT election).

### Article 6 — Representations and Warranties (Seller & Buyer)
- **Seller Warranties (Knowledge-Qualified & Disclosed):** Seller is sole owner of original clean-room code (`CB-05` deed attached); zero `@hatch` (`apps/brand-studio/`) files reside in Schedule A package; delivered software substantially matches `docs/FINAL_RELEASE_BASELINE.md` and `docs/VERIFIED_PRODUCT_CAPABILITIES.md`. **EXPLICIT DISCLAIMER:** Except as expressly documented, pre-revenue software is transferred **"AS-IS"** without implied revenue, marketability, or patent non-infringement guarantees beyond clean-room authorship.
- **Buyer Warranties:** Corporate authorization, lawful source of funds, OFAC/sanctions compliance, and independent technical evaluation reliance.

### Article 7 — Disclosure Schedules (`Known Limitations & Open Items`)
- Incorporates `docs/ACQUISITION_RISK_REGISTER.md` & `release/KNOWN_LIMITATIONS.md` directly into APA Disclosure Schedules (disclosing `$0` ARR, `CB-01..07`, non-implemented features `AI Video Diffusion` / `Animation` / `Social OAuth`, sync SQLite concurrency limits, and `SEC-01..05`). Seller incurs **zero breach liability** for properly disclosed items.

### Article 8 — Technical Acceptance Procedure
- References mutually agreed **18-Point Acceptance Schedule** (`docs/FINAL_TECHNICAL_ACCEPTANCE.md`). Buyer inspects checksums & clean startup within `[3–5]` business days; Seller has `[5]` business days to patch objective reproducible regressions.

### Article 9 — Transition Support (`Separate SLA`)
- Governed by fixed hours (`TRANSITION_SUPPORT_OPTIONS.md` — Option B `15h/14d` or Option C `30–40h/30d`), strictly limited to onboarding and bug triage on delivered v1.0.0-RC.1 features. Excludes perpetual support or new feature engineering.

### Article 10 — Liability Cap & Risk Allocation *(Counsel Review Mandatory)*
- Aggregate liability of Seller for any breach of non-fraudulent representations/warranties strictly **capped at `[100% — negotiated cap]` of Purchase Price actually received in cleared funds**. Mutual exclusion of indirect, consequential, or lost-profit damages.

### Article 11 — Confidentiality & Non-Compete Tailoring *(Counsel Review Mandatory)*
- Bilateral confidentiality surviving Closing for `[3]` years regarding transaction pricing and excluded UniEraX operations.
- **Narrow Non-Compete Carve-Out:** Any Seller non-compete (`[12–24]` months) applies solely to standalone BrandDNA/SceneGraph Creative Studios directly competing with Creator Engine and **expressly preserves Seller's full right to develop and commercialize Business OS, OneCity, Q-SAFE, AIX-500, and UniEraX's unrelated products**.

### Article 12 — Closing Conditions
- Signed APA + IP Deed; verified POF / Escrow settlement; cleared SBP/FX banking compliance documentation; SHA-256 verification passing.

### Article 13 — Governing Law & Dispute Resolution *(Counsel Review Mandatory)*
- `[Governing Law — e.g., England & Wales / Delaware / Singapore / Pakistan — Subject to Bilingual Tax & Enforceability Counsel Review]` + binding international commercial arbitration (`ICC` / `LCIA` / `SIAC`) or court venue as agreed by counsel.

---
*Status: **DRAFT — NOT APPROVED FOR EXECUTION.** Zero legal commitment created.*
