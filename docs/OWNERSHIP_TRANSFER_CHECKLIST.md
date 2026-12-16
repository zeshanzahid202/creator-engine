# Creator Engine — Controlled Ownership Transfer Checklist (`docs/OWNERSHIP_TRANSFER_CHECKLIST.md`)

**Execution Status:** **PENDING CLOSING (`0` Transfers Performed During Day 13)**  
**Firewall Rule:** Creator Engine transfers independently. Under NO circumstance may Seller transfer personal accounts, shared UniEraX infrastructure, `Business OS`, `OneCity`, `Q-SAFE`, `AIX-500`, quarantined `apps/brand-studio/`, or local private databases.

---

## Thirteen-Point Asset Transfer Protocol (Section 22)

| # | Transfer Item | Controlled Handoff Procedure *(Post-Escrow Funding ONLY)* | UniEraX Separation Check | Current Day 13 Status |
| :-: | :--- | :--- | :--- | :---: |
| **1** | **Source Code Repositories** | Deliver clean scrubbed Git bundle / archive (`dev/acquisition-mvp` clean-room branch without private `.env`/internal pricing history). | Confirm `0` unrelated UniEraX projects in bundle | **Not Transferred** *(Packaged Internally Only)* |
| **2** | **Approved Release Packages** | Deliver `Creator-Engine-Acquisition` clean package + `RELEASE_MANIFEST.json` + `CHECKSUMS.sha256` verified byte-for-byte. | Excludes `apps/brand-studio/`, `storage/*.db*`, `dist/` PII | **Packaged Internally Only** |
| **3** | **Product Documentation** | Deliver `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md`, `API-REFERENCE.md`, `DATABASE-SCHEMA.md`, `BUYER_HANDOVER_GUIDE.md`. | Excludes internal Days 8–13 valuation/negotiation memos | **Prepared Internally** |
| **4** | **Transferable Product Assets** | Transfer pitch deck, `12` screenshots, `~75s` VP9 video, standalone website (`apps/website` if elected), & procedural templates. | Remove parent `UniEraX` branding post-close (`14–30d`) | **Prepared Internally** |
| **5** | **Product Domains *(If Included)*** | Only transfer domain(s) dedicated 100% to Creator Engine (`None purchased` currently at `PKR 0`). | **Never transfer `unierax.*` parent corporate domains** | **Not Applicable / None** |
| **6** | **Deployment Resources *(If Included)*** | Deliver `scripts/start-local.*`, Alembic migrations (`0001..0003`), & CI guidelines cleanly (`0` live paid servers provisioned). | Zero shared cloud accounts transferred | **Prepared Internally** |
| **7** | **Buyer-Controlled Access Credentials** | Buyer rotates `SECRET_KEY` (`>=64` chars), generates fresh admin login via `/auth/register`, & inserts Buyer's own LLM/FFmpeg endpoints. | **Zero** Seller passwords, tokens, or personal API keys shipped | **Verified Clean (`0` secrets)** |
| **8** | **Intellectual Property Assignment Docs** | Deliver fully signed `IP Assignment Deed` (`CB-05` + APA Schedule C) taking legal effect synchronously upon funds settlement. | Explicitly carves out Schedule B UniEraX IP | **BLOCKED (`CB-05` Counsel Draft Req.)** |
| **9** | **Third-Party License Disclosures** | Deliver `SBOM_RELEASE_RC1.cdx.json` (`358` comps), `docs/THIRD_PARTY_NOTICES.md`, & `FINAL_LICENSE_DISCLOSURES.md` (`CB-01..03`, `CB-06`). | Separates buyer LGPL runtime duty cleanly | **Prepared Internally** |
| **10** | **Technical Acceptance Records** | Exchange buyer-signed `Acceptance Confirmation` against the 18-point checklist (`FINAL_TECHNICAL_ACCEPTANCE.md`). | Bounded `[3–5]` business-day verification window | **Pending Buyer / Closing** |
| **11** | **Payment Verification** | Bank FX desk confirms irrevocable settled USD SWIFT MT103 credit + SBP `e-PRC` (or Escrow final wire disbursement). | Zero IP release on screenshots | **Pending Buyer / Escrow** |
| **12** | **Seller Access Removal** | Upon buyer acceptance & settlement, Seller revokes all temporary evaluation vault tokens & archives read-only legal close copy. | Confirm clean break (`0` lingering write hooks into buyer repo) | **Pending Closing** |
| **13** | **Buyer Ownership Confirmation** | Countersigned Closing Certificate confirming Schedule A receipt & Schedule B non-interference; transition onboarding begins (`Option B/C`). | Confirm Buyer rebranding timeline (`14–30` days) | **Pending Closing** |
