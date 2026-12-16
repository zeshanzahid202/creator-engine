# Creator Engine — Buyer Verification & Transaction Fraud Defense Checklist (`acquisition/56-buyer-verification/`)

**Purpose:** Protect UniEraX from fake buyers, credential/source-code harvesting, IP theft disguised as "due diligence," unauthorized brokers, and advance-fee or escrow payment fraud.

---

## 1. Stage-Gated Verification Protocol (Mandatory Before Escalation)

### Gate V1 — Prior to Level 2 NDA & Technical Deep-Dive
- [ ] **Corporate Domain Check:** Counterparty emails strictly from the company's official primary domain (`@frontify.com`, `@bynder.com`, `@cloudinary.com`, etc.) — **automatic block** on `@gmail.com`, `@outlook.com`, `@proton.me`, or lookalike typo domains.
- [ ] **SPF / DKIM / Header Inspection:** Verify incoming email authentication headers pass cleanly without spoofing flags.
- [ ] **Identity & Role Cross-Check:** Confirm sender name and title match official corporate website leadership, Crunchbase/PitchBook, or verified LinkedIn corporate profile (minimum 12+ months tenure or public press release).
- [ ] **Authority & Mandate:** Ask directly whether they hold internal M&A / engineering evaluation sponsorship or are an unauthorized third-party finder/broker. *(No commission paid to uncontracted brokers.)*

### Gate V2 — Prior to Level 3 Source-Code Inspection (`creator-engine-v1.0.0-RC.1.zip`)
- [ ] **Corporate Registry Verification:** Verify active legal entity standing on official national registry (e.g., UK Companies House, US Delaware/State Secretary of State, EU e-Justice / KVK Netherlands, Swiss UID / Zefix, Canadian Corporations Canada, ASIC Australia).
- [ ] **Signed Mutual NDA (MNDA):** Executed by an authorized officer (`CEO`, `CFO`, `VP`, `General Counsel`, `Head of CorpDev`) using legal entity name, registered address, and verifiable e-signature audit trail (DocuSign/Adobe Sign/wet-ink PDF).
- [ ] **No Conflict / Competitor Fishing Check:** Confirm buyer isn't simply an early unfunded direct clone-builder fishing for exact `SceneGraph` / `BrandDNA` source recipes (`Require written valuation-range alignment first`).
- [ ] **Evaluation License Watermark:** Issue `EVALUATION_MANIFEST.json` inside time-bounded (`7–10` day) read-only archive.

### Gate V3 — Prior to Signing LOI / Releasing Level 4 Closing Package
- [ ] **Signatory Authority Confirmation:** Confirm LOI/APA signer holds board/corporate officer authority to bind the acquiring legal entity.
- [ ] **Proof of Funds / Acquisition Capacity Check:** For private buyers `<250` employees or unfamiliar SPVs, require bank comfort letter, verified escrow deposit proof, or audited cash/PE fund confirmation matching the transaction price (`$50K–$140K`).
- [ ] **Sanctions & Compliance Screening:** Verify acquiring entity and ultimate beneficial owners (if known) against US OFAC, UK OFSI, and EU sanctions lists (free public search portals) so cross-border SWIFT wire settlement will not freeze in correspondent banking.
- [ ] **Escrow / Bank Verification:** Never accept buyer-chosen obscure "private escrow websites." Use **only** seller-vetted recognized corporate bank SWIFT wire (`SBP Form R` compliant) or mutually agreed reputable international legal/corporate escrow (`58-payment-and-handover/TRANSACTION_PLAN.md`).

---

## 2. Automatic Red Flags (Trigger Immediate Freeze & Review)

1. Pressures seller to waive MNDA or send full Git repo in first 1–2 emails ("just zip the code so our devs can look over the weekend").
2. Uses free webmail or WhatsApp/Telegram exclusively while claiming to represent a `$50M+` public/PE-backed SaaS company.
3. Demands seller pay upfront "legal verification fees," "escrow onboarding deposits," "crypto gas/test deposits," or "software certification charges." (**Hard scam indicator — immediate permanent block.**)
4. Insists on `100%` IP assignment signature **before** escrow funding or wire confirmation.
5. Requests `UniEraX` unrelated repositories, personal databases, or live API keys during technical diligence.
