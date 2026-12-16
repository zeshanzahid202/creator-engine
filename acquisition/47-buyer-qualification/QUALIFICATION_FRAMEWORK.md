# Creator Engine — Strategic Buyer Qualification Framework (`acquisition/47-buyer-qualification/`)

**Framework Version:** `v1.0` (`2026-12-16`)  
**Scope:** All `124` international prospective buyers in `acquisition/34-buyer-database/MASTER_BUYER_DATABASE.csv`  
**CRM Pipeline Alignment (Day 11 Section 8):**  
`Researched` → `Qualified` → `Outreach Approved` → `Contacted` → `Replied` → `Discovery` → `Demonstration` → `Technical Evaluation` → `Due Diligence` → `Negotiation` → `Letter of Intent` → `Agreement` → `Closed` *(plus terminal exclusions `Rejected` / `Disqualified` / `Suppressed`)*.

---

## 1. Explainable 100-Point Buyer Qualification Rubric (Day 11 Section 7)

Unlike Day 8–10's pre-outreach research fit score (`Total_Score_100`), the Day 11 Qualification Score explicitly separates **desk-verifiable structural fit (70 pts max)** from **interaction-verified deal reality (30 pts max)** so no cold prospect is ever inflated into "high intent":

| # | Dimension | Max Pts | Evaluation Basis & Scoring Rules | Pre-Outreach Evidence Status (`2026-12-16`) |
| :-: | :--- | :---: | :--- | :--- |
| **1** | **Strategic Alignment** | **25** | Exact product/ecosystem gap mapped to SceneGraph v1.0, BrandDNA v1.0, QualityGate, or Campaign DAG (carried from `MASTER_BUYER_DATABASE.csv` `Strategic_Alignment_25`). | **Verifiable via public docs** (`12–24 / 25`) |
| **2** | **Genuine Acquisition Intent** | **20** | Explicit reply expressing acquisition/asset-purchase interest (`+10`), discovery call completed (`+15`), written architecture/LOI timeline confirmed (`+20`). `0` if uncontacted or cold. | **`0 / 20` (Unverified — 0 Outreach Sent)** |
| **3** | **Decision-Making Authority** | **15** | Derived strictly from verified contact research: `13–15` if named CEO/Founder/CTO/VP CorpDev + explicit business channel (`email`/IR/M&A portal); `9–12` if public corporate/M&A form; `6–8` if indirect parent HoldCo / PE approval required. | **Desk-verifiable** (`7–15 / 15`) |
| **4** | **Acquisition Capacity** | **15** | Funding, scale, headcount (`>=80` staff or documented M&A history), and balance-sheet/PE capacity to absorb a `$35K–$275K` cash technology asset purchase (`Est_Capacity_15`). | **Verifiable via public filings/databases** (`9–15 / 15`) |
| **5** | **Technical Integration Compatibility** | **15** | Stack and architectural synergy across JSON/SVG/PDF/WebM/REST SDK boundaries (`round((Integration_Potential_20 + Tech_Alignment_15) * 15 / 35)`). | **Desk-verifiable** (`9–15 / 15`) |
| **6** | **Confidentiality & Transaction Readiness** | **10** | Corporate domain verified + bilateral MNDA executed (`+4`), buyer technical diligence owner named (`+3`), timeline & IP/closing counsel readiness confirmed (`+3`). | **`0 / 10` (Unverified — 0 NDAs Active)** |
| — | **Total Possible Score** | **100** | **Maximum Pre-Outreach Score = `70 / 100`** (`25 + 0 + 15 + 15 + 15 + 0`). Scores above `70` require documented buyer interaction. | **Max Observed Today = `67 / 100`** |

---

## 2. Qualification Decision Rules & Disqualification Gates

Every prospective company is deterministically assigned one classification and CRM stage by [`qualify_buyers.py`](qualify_buyers.py):

1. **`Disqualified` (`Avoid_PreRevenue = YES`) → CRM Stage: `Rejected`:**
   - Companies whose documented investment thesis strictly mandates trailing ARR/EBITDA (`SaaS.group`, `Tiny Ltd.`, `SureSwift Capital`, `Constellation`, etc.) or hyper-scale deals (`Bending Spoons` `$100M+`), synced with `acquisition/40-outreach-automation/suppression_list.csv`. **`9` companies excluded.**
2. **`Tier 1 — Priority Qualified` (`Desk Score >= 58 / 70` AND `Avoid = NO`) → CRM Stage: `Qualified`:**
   - Strong strategic gap (`>= 20/25`), verifiable authority (`>= 10/15`), sufficient capacity (`>= 12/15`), and tight architectural fit (`>= 12/15`). Prioritized for Wave-1 executive outreach **only after** `CB-01/CB-03/CB-05`, domain SPF/DKIM/DMARC, and explicit owner sign-off pass.
3. **`Tier 2 — Qualified Candidate` (`Desk Score 50–57 / 70` AND `Avoid = NO`) → CRM Stage: `Qualified`:**
   - Solid Category A/B/C/D strategic candidates staged for Wave-2 outreach or secondary fallback positioning.
4. **`Tier 3 — Secondary Research Pool` (`Desk Score < 50 / 70` AND `Avoid = NO`) → CRM Stage: `Researched`:**
   - Lower near-term fit or indirect corporate access; retained in research pool unless targeted outreach yields poor signal in Tier 1/2.

---

## 3. Live Qualification Snapshot (`2026-12-16`)

Run `python acquisition/47-buyer-qualification/qualify_buyers.py` to regenerate [`QUALIFIED_BUYERS.csv`](QUALIFIED_BUYERS.csv) and synchronize [`acquisition/30-buyer-crm/BUYER_PIPELINE.csv`](../30-buyer-crm/BUYER_PIPELINE.csv):
- **Total Companies Evaluated:** `124`
- **`Qualified` (`Tier 1 + Tier 2` pre-outreach):** Verified in `QUALIFIED_BUYERS.csv`
- **`Researched` (`Tier 3` secondary):** Verified in `QUALIFIED_BUYERS.csv`
- **`Outreach Approved` / `Contacted` / `Replied` / `Discovery` / `Demonstration` / `Technical Evaluation` / `Due Diligence` / `Negotiation` / `Letter of Intent` / `Agreement` / `Closed`:** **`0`** across every active external stage.
- **`Rejected` / Disqualified:** **`9`** (`Avoid_PreRevenue = YES`).

---

## 4. Transition Rules to Reach `> 70 / 100` (Post-Approval Execution Only)

A buyer may only score above `70 / 100` when logged events verify **both** dimensions below:
- **Unlock `Genuine Acquisition Intent (0 -> 20)`:** Written corporate-domain reply asking about asset acquisition/IP transfer (`+8`), completed 20-minute discovery call (`+14`), technical sandbox evaluation requested (`+17`), written valuation/timeline confirmation (`+20`).
- **Unlock `Confidentiality & Transaction Readiness (0 -> 10)`:** Verified corporate domain + non-disqualifying sanctions/registry check (`+3`), signed Mutual NDA (`+7`), named M&A counsel / escrow mechanism confirmed (`+10`).
