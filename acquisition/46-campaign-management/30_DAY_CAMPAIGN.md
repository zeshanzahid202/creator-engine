# Creator Engine — Rolling 30-Day International Acquisition Campaign Plan

**Prerequisite Gate (`COMMERCIAL_READINESS_DECISION.md`):** Week 1 outbound sending **CANNOT start** until `CB-01` (audited LGPL FFmpeg verification), `CB-03` (wheel DLL check), `CB-05` (Founder IP Assignment Deed draft/execution), corporate email SPF/DKIM/DMARC setup, and explicit owner approval of `PILOT_APPROVAL_QUEUE.csv` are completed.  
**Nature of Plan:** Operational sales cadence — **NOT a guaranteed sale timeline or forecasted deal outcome.**

---

## Week 1 — Readiness Closure & Controlled Pilot Outreach (`15` Prospects)
- **Prerequisite Verification:** Complete `CB-01/CB-03/CB-05`, verify SPF/DKIM/DMARC mailbox (`<= 15–20` manual emails/day), and obtain signed owner approval for Pilot Slots `#1–#15`.
- **Execution:** Dispatch Wave-1 personalized initial notes (manual send / verified corporate web forms for strict CASL/German jurisdictions; zero automated scraping or LinkedIn bots).
- **Logging:** Record exact actual timestamps inside `BUYER_PIPELINE.csv` and regenerate `SALES_METRICS.csv` via `outreach_engine.py`.

## Week 2 — Feedback, Refinement & Wave-2 Expansion (`Ranks #16–#35`)
- **Review Genuine Responses:** Categorize replies honestly (`Replied`, `Discovery`, `Not Interested`, `Opted Out` -> instant add to `suppression_list.csv`).
- **Refine Messaging:** Adjust positioning emphasis (`Option A/C` full white-label vs `Option B` BrandDNA/SceneGraph core engine carve-out) based on real buyer feedback.
- **Controlled Follow-Ups:** Send Day 4–5 / Day 10–12 follow-ups ONLY to non-opted-out active threads; open Wave-2 (`Ranks #16–#35`) with owner approval.

## Week 3 — Live Discovery Calls & Sandbox Demonstrations (`Stage 2`)
- **Conduct Discovery Meetings:** Run `25-minute` structured calls (`DISCOVERY_PLAYBOOK.md`) with live `127.0.0.1` isolated sandbox workflows (`run-sandbox-demo.ps1`).
- **Integration Scoping:** Map exact buyer technical integration requirements (e.g., PostgreSQL + Redis queue extraction or `@creator-engine/*` SDK embed) without disclosing internal `$50K` reserve.
- **Qualify Serious Prospects:** Advance qualified buyers into Mutual NDA review (`DUE_DILIGENCE_CHECKLIST.md`).

## Week 4 — Confidential Due Diligence & Offer Evaluation (`Stage 3–4`)
- **Confidential Data Room:** Share Stage-3 folders (`03-`, `04-`, `05-`, `09-`, `10-`, `SBOM_RELEASE_RC1.cdx.json`) strictly under signed MNDA and buyer identity verification (`BUYER_VERIFICATION.md`).
- **LOI & APA Assessment:** Evaluate any genuine written LOIs/offers strictly against owner-approved thresholds (`NEGOTIATION_PLAYBOOK.md`) with qualified IP & M&A counsel.
- **Fallback Pivot Check (`Acquire.com` Readiness):** If strategic tuck-in offers remain below reserve at Day 30, transition cleanly to securing `2–5` pilot/OEM revenue customers so `Acquire.com` & 3x–4x ARR multiples unlock.
