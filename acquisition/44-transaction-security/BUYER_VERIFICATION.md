# Creator Engine — Staged Buyer Verification & Transaction Security Checklist

**Purpose:** Protect UniEraX proprietary source code, internal databases, credentials, and excluded parent IP against social engineering, unpaid code harvesting, and escrow fraud during M&A diligence.

---

## PART I: Staged Buyer Identity Verification Gate

| Gate Check | Stage Required | Exact Verification Action | Pass / Fail Rule |
| :--- | :---: | :--- | :--- |
| **1. Corporate Identity & Domain Match** | Prior to Stage 2 | Verify sender email uses exact corporate domain matching `Official_Website` in `MASTER_BUYER_DATABASE.csv` (reject `@gmail.com`, `@outlook.com`, or lookalike domains). | **FAIL** on free webmail unless verified executive redirect |
| **2. Role & Authority Confirmation** | Stage 2 | Cross-check representative's name & title (`CTO`, `VP Product`, `Corp Dev`, `CEO`, `M&A Director`) against public corporate leadership pages / verified LinkedIn profile. | Require corporate sponsor before technical DD |
| **3. Stated Acquisition Scope** | Stage 2 | Confirm buyer seeks legitimate software/IP tuck-in (`Option A/B/C`), NOT free code samples, unpaid RFP labor, or unrelated UniEraX products. | Reject generic solicitation |
| **4. Executed Mutual NDA (`MNDA`)** | Prior to Stage 3 | Legal counsel-approved MNDA signed by authorized corporate signatory **before** sharing read-only Stage-3 code snapshot (`SBOM_RELEASE_RC1`, `engines/*`). | **HARD GATE** for Stage 3 |
| **5. Staged Minimal Access** | Stage 3 | Provide squashed/time-bounded read-only clean-room snapshot ONLY (`creator-engine-v1.0.0-RC.1.zip` verified via manifest); **NEVER grant root Git admin, private DBs, or `.env` access**. | Revoke access within `14 days` if talks stall |

---

## PART II: Transaction Fraud & Risk Red-Flag Checklist (Section 20)

Stop immediately and escalate to UniEraX owner + legal counsel if ANY warning sign occurs:
- [ ] Request for complete raw source code repository **prior** to Stage-2 live demo and executed MNDA.
- [ ] Pressure to skip MNDA/LOI formalities or execute informal email-only IP assignments before payment clears.
- [ ] Requests for direct local machine credentials, API keys, cloud console passwords, or production/dev SQLite DB files (`storage/`).
- [ ] Unusual or unverified escrow/payment mechanics (crypto transfers from anonymous wallets, unrecognized offshore escrow sites, or requests for seller to pay "upfront diligence/legal registration fees").
- [ ] Demands to transfer corporate UniEraX brand domains or unrelated UniEraX product assets outside APA Schedule A.
- [ ] Requests to commit code changes directly into buyer-controlled repos prior to closing & escrow settlement.

**Mandatory Closing Standard:** Source transfer and IP assignment schedules execute **concurrently** with cleared funds settlement via a mutually verified tier-1 escrow agent (e.g., Escrow.com or M&A law firm client trust account).
