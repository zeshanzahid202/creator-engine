# Creator Engine — Buyer Confidentiality & Staged IP Disclosure Policy

**Effective For:** Pre-Outreach through Transaction Closing (`Creator Engine v1.0.0-RC.1`)  
**Core Rule:** **Zero full source code, secrets, private databases, customer/synthetic test DBs, or excluded UniEraX parent assets may be disclosed prior to Stage 3/4 controls.**

---

## 1. Staged Disclosure Matrix

| Disclosure Stage | Buyer Qualification Gate | Approved Materials for Sharing | Strictly Prohibited Materials | Required Safeguards |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 1: Public / Initial Teaser** | None (Cold/Warm Corporate Development or Strategic Inquiry) | - One-sentence & executive teaser (`POSITIONING_STRATEGY.md` public summary)<br>- Verified capability list (`SceneGraph v1.0`, `BrandDNA v1.0`, DAG, Batch CSV, SVG/PNG/PDF/WAV/WebM)<br>- Approved redacted UI screenshots (`acquisition/08-product-demonstration/*.png`)<br>- Sanitized <=3 min walkthrough video<br>- High-level tech stack overview (`React 18 / FastAPI / Python / TS`) | - Full source repository or RC ZIP archive<br>- `BUYER_DATABASE.csv` / internal valuation numbers / asking floors<br>- Database schemas (`0001..0003` SQL DDL) or API endpoints source<br>- Private keys, `.env`, local machine paths, `storage/` files<br>- Any `UniEraX` excluded 6-product roadmaps or `apps/brand-studio` | Teaser reviewed against strict factual accuracy; zero exaggerated revenue/AI claims; zero UniEraX parent entanglement. |
| **Stage 2: Qualified Buyer Review** | Confirmed corporate buyer identity + corporate domain email + strategic rationale alignment (verbal/email NDA or mutual confidentiality acknowledgment) | - `01-product-overview/`, `02-technical-architecture/` summaries<br>- `docs/FINAL_PRODUCT_AUDIT.md` (exact 18-module honest status)<br>- `docs/FINAL_TEST_REPORT.md` & `docs/PERFORMANCE_BENCHMARKS.md`<br>- Live controlled screen-share demonstration running locally on synthetic data<br>- Read-only Swagger/OpenAPI schema summary (redacted host details) | - Clone access to Git repository or `dist_rc/creator-engine-v1.0.0-RC.1.zip`<br>- Proprietary engine internals (`engines/reflow/layout_solver.py`, `engines/quality/quality_gate.py`, `workflow_engine.py`)<br>- Internal valuation discounts/minimum acceptable price (`$50K`)<br>- Unverified third-party Hatch files | Live demo run strictly in isolated temp sandbox (`ce_day7_live_qa`-style synthetic data, zero personal DBs). Watermark slide decks with buyer name & date. |
| **Stage 3: Confidential Technical & Legal Due Diligence** | Signed **Mutual Non-Disclosure Agreement (MNDA)** reviewed by counsel + written non-binding Letter of Intent (LOI) or formal DD term sheet | - `03-intellectual-property/`, `04-licensing-compliance/`, `05-security-audit/`, `09-deployment-handover/`, `10-commercial-blockers/`<br>- Complete `SBOM_RELEASE_RC1.cdx.json` & `THIRD_PARTY_NOTICES.md`<br>- **Controlled read-only / time-limited source code review** (`creator-engine-v1.0.0-RC.1.zip` clean-room branch ONLY — no screen/fork rights prior to close, tracked via SHA-256 manifest `RELEASE_MANIFEST_v1.0.0-RC.1.json`)<br>- Buyer-verified clean-install test session in isolated environment | - `.git` full history if legacy commits reference local paths or excluded items (use squashed/clean-room RC snapshot for initial code audit)<br>- `apps/brand-studio/` (`CB-04` Hatch code)<br>- `storage/unierax.db`, `apps/brand-studio/app.db*`, `_backups/`<br>- Other UniEraX parent company IP | Mandatory Mutual NDA with explicit **no-reverse-engineering / no-competing-use** clauses if acquisition does not close; exclude internal valuation/strategy docs (`14-`, `15-`, `18-`) from buyer data room! |
| **Stage 4: Authorized Transaction & Closing** | Executed Asset Purchase Agreement (APA) + signed Founder IP Assignment Deed + verified escrow/wire settlement | - Complete clean-room Git branch/bundle + build scripts<br>- Signed IP Assignment & Transfer schedules<br>- `39`-table Alembic schema & documentation<br>- Agreed white-label rebrand configuration (`DEFAULT_WHITE_LABEL_CONFIG`)<br>- Capped engineering handover sessions (`BUYER_HANDOVER_GUIDE.md`) | - UniEraX corporate trademark, domain, and remaining 6 products<br>- Any personal API keys, local dev `.env`, or synthetic/dev SQLite DBs<br>- Host GPLv3 `ffmpeg.exe` (`CB-01`) | Transaction settled via reputable escrow (e.g., Escrow.com or M&A law firm trust account) simultaneously with repository handover and seller non-retention purge certification where contracted. |

---

## 2. Internal Confidential vs. Buyer-Facing Data Room Separation
- **Strictly Internal Only (NEVER share with buyers):**
  - `acquisition/14-valuation-research/` (`VALUATION_REPORT.md` reserve/negotiation strategy)
  - `acquisition/15-buyer-research/` (`BUYER_DATABASE.csv`, `TOP_25_BUYERS.md`)
  - `acquisition/18-commercial-risks/` (internal prioritization & margin negotiation notes — share `10-commercial-blockers/` transparent legal checklist in Stage 3 instead)
  - `acquisition/19-outreach-preparation/`
- **Approved Stage 2–3 Buyer Data Room Folders:**
  - Stage 2: `01-product-overview`, `02-technical-architecture`, `06-testing-evidence`, `07-performance-benchmarks`, `08-product-demonstration`, `12-market-intelligence` (public stats summary only), `16-market-positioning` (approved elevator/technical copy only).
  - Stage 3 (Post-NDA): `03-intellectual-property`, `04-licensing-compliance`, `05-security-audit`, `09-deployment-handover`, `10-commercial-blockers`, `11-acquisition-summary`.

*(Reminder: Generated confidentiality and transaction frameworks are operational checklists, not legal representation. Have qualified IP/M&A counsel draft the actual MNDA and APA before Stage 3.)*
