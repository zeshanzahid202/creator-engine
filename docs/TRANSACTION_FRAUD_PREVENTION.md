# Creator Engine — Transaction Fraud & IP Theft Prevention Checklist (`docs/TRANSACTION_FRAUD_PREVENTION.md`)

**Audit Date:** 2026-12-16  
**Scope:** Defends UniEraX against advance-fee schemes, spoofed corporate buyers, payment interception, and premature source-code exfiltration during cross-border IP transactions (`$50K–$140K+`).

---

## Mandatory Anti-Fraud Controls (All 11 Section 18 Vectors Covered)

| # | Fraud / Risk Vector | Explicit Red Flag Signal | Mandatory Seller Defense & Hard Verification Control |
| :-: | :--- | :--- | :--- |
| **1** | **Fake Acquisition Representatives** | Emails from `@gmail.com`, `@outlook.com`, lookalike typo domains (`frontify-ma.com`), or Telegram-only "CorpDev VPs" | Reject all non-corporate email domains; require video call on corporate calendar invite + email header SPF/DKIM verification + cross-check with official company directory. |
| **2** | **Fake Escrow Websites** | Buyer insists on a little-known or newly registered escrow domain ("verified-global-escrow-inc.com") | **HARD STOP.** Accept ONLY seller-vetted **`Escrow.com`** (verified via direct typed URL + KYC) OR a verifiable **Bar-Registered International M&A Law Firm Trust / Direct Corporate SWIFT Wire**. |
| **3** | **Forged Payment Confirmations** | Buyer sends a PDF "wire receipt" or Escrow screenshot demanding immediate repo transfer before funds clear | **NEVER** trust screenshots or email PDFs. Confirm funds exclusively inside official logged-in Escrow dashboard (`"Funded - Hold"`) or confirmed bank SWIFT credit with your bank FX officer. |
| **4** | **Fraudulent Bank / Payment Instructions** | Counterparty claims sudden intermediary routing change or requests wiring to a different third-party account | Freeze closing immediately; verify any banking detail on an independent voice/video callback with known corporate officer / escrow agent. |
| **5** | **Requests for Upfront Processing Fees** | Buyer/escrow demands Seller pay "compliance deposits", "crypto verification gas", "legalization fees", or "anti-money-laundering release charges" | **100% Confirmed Advance-Fee Scam.** Terminate engagement permanently and log domain in suppression register. Zero genuine M&A buyers ask sellers to wire cash upfront. |
| **6** | **Premature Source Code Disclosure** | Buyer pushes to inspect raw Git repo / full zip in initial email without MNDA or domain check | Strictly follow Stages 1–4 (`TRANSACTION_SECURITY_PLAN.md`): Stage 1 = Pitch/Video; Stage 2 = Signed MNDA + Live Localhost Screenshare; Stage 3 = Watermarked evaluation ZIP (`7–10` days expiry) only after registry check. |
| **7** | **Unauthorized Repository Access** | Requests for live GitHub collaborator invites or SSH/deploy keys prior to APA Closing Settlement | Never add external users to private origin repositories; distribute time-stamped clean ZIP bundles with `EVALUATION_MANIFEST.json` during Stage 3 only. |
| **8** | **Unverified Payment Intermediaries / Uncontracted Finders** | Third-party "brokers" demand `10%–20%` fee or ask to intermediate escrow funds on behalf of Buyer | Require direct principal-to-principal contracting and direct bank-to-bank settlement; refuse uncontracted fee claims in writing upfront. |
| **9** | **Last-Minute Settlement Changes Before Closing** | Switching from cash wire/escrow to convertible notes, crypto tokens, or unverified promissory notes at 11th hour | Pause signing automatically; treat as a material contract reset requiring fresh Founder + Counsel approval. |
| **10** | **Artificial Pressure to Bypass Safeguards** | Urgent "wire closes in 2 hours or deal dies, skip MNDA / legal review" tactics | Reject urgency manipulation cleanly; institutional M&A deals verify registry, contracts, and escrow methodically (`3–10` business day windows). |
| **11** | **Requests for Unrelated UniEraX Assets** | Buyer diligence requests access to **UniEraX**, **Business OS**, **OneCity**, **Q-SAFE**, **AIX-500**, or local private `storage/unierax.db` | Reject immediately citing Schedule B Exclusion; confirm all evaluation archives run strictly through sanitized `scripts/build_release_rc.py`. |
