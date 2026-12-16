# Creator Engine — Cross-Border Payment, Tax Compliance & Handover Plan (`acquisition/58-payment-and-handover/`)

**Prepared:** 2026-12-16 *(PKR 0 planning phase; verified cross-border mechanics researched 2026-12-16)*  
**Seller Jurisdiction:** Pakistan (UniEraX Founder / Transferring Entity)  
**Target Transaction Currency:** USD (`$50,000 – $140,000+` strategic asset transfer band)

> **Compliance Disclaimer:** International tax treatment (Pakistan Income Tax Ordinance Section 154A vs capital gains on IP/software asset disposal), SBP Foreign Exchange Manual reporting, and escrow structure **must** be signed off by a qualified Pakistani Chartered Accountant (CA) and corporate/tax lawyer before invoicing or accepting closing wires.

---

## 1. Payment Rail Verification Matrix (`Pakistan Cross-Border Realities — Checked 2026-12-16`)

| Payment Channel | Available Direct to Pakistan Local Entity? | Viability for `$50K–$140K` Software/IP Exit | Verified Operational Constraints & Costs | Recommendation |
| :--- | :---: | :---: | :--- | :---: |
| **1. Direct Corporate Bank SWIFT Wire *(SBP Compliant)*** | **Yes** | **PRIMARY RECOMMENDED RAIL** | **State Bank of Pakistan (SBP) Rule Check:** SBP raised the explicit **Form "R"** exemption threshold up to **US$ 25,000** (`2025–2026`); because `$50K–$140K+` IP sales exceed `$25K`, coordinate **before transfer** with buyer & your Pakistani commercial bank's FX/Export desk to submit signed **APA + Invoice + Form "R"** and obtain verifiable digital **e-PRC / S-PRC** (Proceeds Realization Certificate) & EXFCA/ESFCA retention handling (`up to 50%` USD retention in ESFCA under SBP IT exporter rules if eligible). | **Use as Primary Settlement Rail** |
| **2. Escrow.com** | **NO (Restricted)** | **Conditional / Blocked for Direct PK Bank** | `escrow.com` explicitly restricts payouts/accounts involving **Pakistan** local bank accounts (`unsupported payout country`). **Usable ONLY if** UniEraX lawfully operates an established foreign corporate entity & matching bank account in a supported jurisdiction (e.g., US LLC / UK Ltd / UAE entity), **never** via mismatching proxy/personal bypasses. | **Do NOT promise Escrow.com unless verified US/UK/UAE corporate entity exists** |
| **3. Law-Firm Trust / IOLTA / Recognized Corporate Escrow** | **Yes *(via Counsel)*** | **RECOMMENDED FOR BUYER TRUST** | Buyer wires USD purchase price into mutually retained US/UK/international M&A counsel trust/escrow account; escrow agent releases SWIFT wire directly to Seller's verified Pakistan corporate bank (with APA & Form "R" packet) the moment SHA-256 repo handover & signed IP Assignment confirm. | **Best Neutral Escrow Option (`Option C/E`)** |
| **4. Wise Business** | **NO (Restricted for PK Residents)** | **Not Supported Direct** | Pakistani-resident businesses **cannot** open direct Wise Business receiving balances (`wise.com` 2025–2026 policy); relies on foreign entity formation (US LLC) which adds entity/tax complexity. | **Not primary rail** |
| **5. Payoneer** | **Yes** | **Backup / Small Milestone Only (`< $25K`)** | High `1%–3%+` FX/withdrawal spread + strict automated AML/source-of-funds freezes on large lump-sum `$50K+` one-time IP transfers unless heavily pre-cleared; does not replace Form "R" / bank e-PRC simplicity for M&A wires. | **Avoid for main closing wire; max small retainer/milestone if pre-approved** |

---

## 2. Pakistan Tax & Export Documentation Checkpoints *(CA Review Required)*

1. **Income Tax Ordinance Section 154A vs. One-Time Capital IP Sale (CRITICAL TAX QUESTION):**
   - Verified `2025–2026` Pakistan statutory rules extend the **0.25% final tax rate** on IT/ITeS export proceeds through **Tax Year 2029** — **strictly conditioned on active PSEB (Pakistan Software Export Board) registration**, **FBR Active Taxpayer List (ATL)** status, timely return filing, and bank realization under SBP IT export purpose codes (`1%` without valid PSEB certificate).
   - **Essential Caveat:** Tax counsel / Chartered Accountant **must verify in writing** whether a **lump-sum exclusive IP / source-code asset sale (APA)** qualifies as Software Export Services under **Section 154A (`0.25%`/`1%`)** OR is classified as **Capital Gains / Disposal of Intangible Business Asset (`Section 37 / 22`)** under buyer's agreement wording and invoicing structure. Structuring invoices/deliverables accurately upfront prevents unexpected tax assessments.
2. **Bank FX Desk Pre-Clearance Checklist (7 Days Prior to Closing):**
   - Notify receiving bank branch Manager & Trade/FX Officer of incoming `$50K–$140K` USD SWIFT wire.
   - Provide pre-executed **APA**, **Schedule A (Creator Engine Software Asset)**, **Invoice**, **PSEB Certificate** (if active), and **FBR NTN/ATL status** so correspondent banks (`Citibank`/`JPMorgan`/`Standard Chartered` NY intermediary) and local SBP desk clear Form "R" without a 2–4 week compliance hold.
   - Request official **e-PRC** immediately upon PKR conversion or **ESFCA** USD retention credit.

---

## 3. Synchronous Secure Handover Protocol (Code-for-Funds Choreography)

Never transfer clean-room `HEAD` git history or execute final unconditional IP Assignment before payment security is locked:

| Step | Action | Trigger / Verification Gate | Deliverable / Control |
| :---: | :--- | :--- | :--- |
| **1. Pre-Close Dry Run** | Generate final clean-room handover archive (`creator-engine-v1.0.0-RC.1-handover.zip` / `git bundle`), run `python -m pytest` + `node --test` + `scripts/create_acquisition_demo.py`, record exact **SHA-256 manifest**. | Signed APA + Verified Buyer Gate V3 (`56-buyer-verification`) | Sealed SHA-256 Handover Manifest (`0` UniEraX excluded projects, `0` quarantined files) |
| **2. Escrow Funding / Irrevocable SWIFT Initiation** | Buyer deposits Closing Funds (`85%–100%`) into mutually appointed counsel escrow OR initiates verified irrevocable MT103 SWIFT wire per APA mechanics. | Escrow Agent Written Funding Confirmation (or Bank Swift MT103 settled funds) | Verified Escrow Deposit Receipt |
| **3. Conditional IP Deed & Code Delivery** | Upload encrypted archive/private repo transfer + signed APA/IP Assignment to escrow release vault. | Buyer verifies SHA-256 checksum matches Step 1 manifest & clean install passes (`48h` inspection window). | Closing Acceptance Certificate signed |
| **4. Funds Settlement & SBP e-PRC** | Escrow releases USD SWIFT wire to UniEraX corporate account (or final `15%` post-CI tranche unlocks per Option E). | Funds cleared in bank + SBP Form "R" & e-PRC issued. | Settlement Receipt + Tax Ledger |
| **5. Transition Handover (`14–30 Days`)** | Conduct capped `15–40 hrs` architecture onboarding, CI pipeline setup (LGPL FFmpeg swap `MEDIA_REQUIRE_LGPL=true`), brand token transfer, and domain/key rotation. | Buyer signs Transition Completion Sign-off. | Post-Closing Sign-off; Revoke all UniEraX access tokens |
| **6. UniEraX Post-Close Hygiene** | Purge Buyer's evaluation copies of any non-sold metadata; archive immutable closing bundle & tax records; **never reuse transferred Creator Engine branding inside UniEraX's other 6 products**. | Closing Complete | Clean separation preserved permanently |
