# Creator Engine — Transaction Security & Controlled Evaluation Plan (`docs/TRANSACTION_SECURITY_PLAN.md`)

**Audit Date:** 2026-12-16  
**Objective:** Govern secure external evaluation, buyer identity/financial screening, cross-border closing mechanics (Pakistan seller -> International buyer), and cryptographic source-code handover without exposing credentials, personal data, or unrelated UniEraX IP.

---

## 1. Controlled Source Code Evaluation Procedure (Day 12 Section 20)

No external evaluation access is granted prior to clearing **CB-01/CB-03/CB-05** legal gates and **explicit Founder written approval**. Once authorized:

| Gate | Stage Permitted | Identity & Legal Prereqs | Approved Scope & Sanitization | Duration & Revocation | Audit Logging |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **Stage 1** | Public Teaser | Corporate email or form inquiry (no webmail) | Public 1-Page Brief, Deck PDF, `12` Screenshots, `~75s` VP9 Video (`21–24`). Zero internal source paths or pricing floors. | Ongoing | CRM entry in `BUYER_PIPELINE.csv` |
| **Stage 2** | **Guided NDA Product & Arch Eval** | Domain check + Leadership role check (`Gate V1`) + **Signed Mutual NDA (MNDA)** | Buyer-watermarked Data Room (`01–11`, `50-integration-proposals`) + **founder-hosted localhost screenshare** (`25-demo-sandbox`). Zero remote code transfer yet. | `10 Business Days` | Meeting record + attendee emails logged |
| **Stage 3** | **Controlled Source Inspection** | Registry check (`SEC`/`Companies House`/`Zefix`) + **Signed MNDA + Evaluation Addendum** + Pricing Band Alignment + **Founder Sign-off** | Clean-room `release/` archive ONLY (`creator-engine-v1.0.0-RC.1-INTERNAL-EVAL.zip` -> stripped of `.env`, `*.db*`, `apps/brand-studio`, UniEraX siblings, and `14–19/27–58` internal docs), stamped with recipient `EVALUATION_MANIFEST.json`. | **`7–10 Business Days` hard expiry** | Issue timestamp, recipient email, SHA-256 hash, & post-expiry deletion attestation |
| **Stage 4** | **Closing Handover** | **Signed LOI & APA**, Proof of Funds (`Gate V3`), **Escrow / Irrevocable Closing Settlement Ready** | Clean Git bundle / archive + Transition Runbook released **synchronously against escrowed closing funds**. | Permanent upon Settlement; otherwise immediate revoke & destroy | Signed `Closing Acceptance Certificate` + SBP `e-PRC` |

---

## 2. End-to-End Cross-Border Transaction Sequence (Section 23)

1. **Buyer Verification (`56-buyer-verification`):** Official corporate domain, executive identity, corporate registry verification, OFAC/OFSI/EU sanctions screen, and Proof of Funds pre-LOI. Reject free webmail, uncontracted brokers, or advance-fee requests immediately.
2. **Confidentiality Arrangements:** Bilateral MNDA defining evaluation-only use, non-reverse-engineering, and return/destroy obligations.
3. **Structured Technical & Commercial Due Diligence:** Levels 1–3 progression using `acquisition/MASTER_INDEX.md` and `docs/BUYER_DUE_DILIGENCE_FAQ.md`.
4. **Agreement Review (Qualified Counsel Mandatory):** Non-binding LOI (`<=14–21 day` exclusivity cap) -> APA + IP Assignment Deed (`CB-05`) + Schedule A (Included Assets) + **Schedule B (UniEraX Firewall)** + Narrow Non-Compete carving out UniEraX's 6 other products + TSA.
5. **Secured Payment Arrangements (`58-payment-and-handover/TRANSACTION_PLAN.md` — Verified `2026-12-16`):**
   - **Verified Constraint — `Escrow.com`:** Explicitly lists Pakistan as a restricted/unsupported direct payout country; usable **only** if Seller lawfully operates a matched supported foreign entity (e.g., US LLC/UK/UAE Corp bank account), **never** mismatched proxy accounts.
   - **Primary Neutral Escrow Recommendation:** Buyer deposits Closing Cash (`85%–100%`) into mutually appointed **International M&A Law Firm Trust / IOLTA Escrow**, which releases USD SWIFT wire to Seller's verified Pakistan corporate bank upon Stage 6 verification.
   - **Direct Corporate SWIFT Compliance (`SBP Form R` & Tax):** Because `$50K–$140K+` exceeds the State Bank of Pakistan **`US$ 25,000`** Form "R" threshold (`2025–2026`), pre-clear executed **APA + Invoice + Form "R"** with the receiving bank's FX desk before wiring to generate verifiable **`e-PRC`**. Confirm **Section 154A (`0.25%` w/ active PSEB & FBR ATL)** vs **capital-gains** tax classification upfront with a Pakistani Chartered Accountant.
6. **Authorized Asset Delivery:** Upload clean SHA-256 verified repository archive to escrow release vault.
7. **Technical Acceptance (`3–5 Business Days`):** Buyer executes `docs/TECHNICAL_ACCEPTANCE_CRITERIA.md` verification on clean target environment.
8. **Ownership & Payment Completion:** Synchronous escrow funds settlement + effective release of IP Assignment Deed -> Transition Services (`14–30` days capped) -> Post-close credential/branding cleanup.
