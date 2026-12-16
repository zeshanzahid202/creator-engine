# Creator Engine — Confidential Due Diligence & IP Access Policy (`acquisition/55-confidential-due-diligence/`)

**Core Security Principle:** Prospective buyers **never** receive full unwatermarked source code, raw repository history, or internal pricing/negotiation strategy until progressive trust, verification, and written confidentiality gates are satisfied.

---

## 1. Strict Internal-Only Blacklist (Never Shared With Any Buyer Stage 1–4)

The following folders contain founder pricing floors, negotiation concessions, CRM notes, and personal databases and must be **strictly excluded** from all buyer data rooms:
- `acquisition/14-valuation-research/`, `15-buyer-research/`, `18-commercial-risks/`, `19-outreach-preparation/`
- `acquisition/27-buyer-personalization/` through `48-buyer-response-analysis/`
- `acquisition/52-valuation-review/`, `53-negotiation-playbook/`, `56-buyer-verification/`, `58-payment-and-handover/` (internal closing notes)
- Quarantined `apps/brand-studio/`, `_backups/`, `storage/*.db`, `.env*`, and `docs/DAY_08..11_*.md` internal strategy reports.

---

## 2. Four-Level Staged Due Diligence Architecture (Sections 16 & 17)

| DD Level | Qualification Gate Required | Exact Materials Shared | Access Control & Watermarking | Max Window |
| :---: | :--- | :--- | :--- | :---: |
| **Level 1 — Public / Initial Interest** | Verified corporate email / inquiry form (`Stage 1`) | Public 1-Page Executive Brief (`21-executive-brief/EXECUTIVE_BRIEF.pdf`), Pitch Deck PDF (`20-pitch-deck`), Product Screenshots (`23-`), `~75s` VP9 Video (`24-`). | Public-safe teaser only; **zero** source paths, internal pricing floors, or confidential metrics. | Unlimited (Teaser) |
| **Level 2 — NDA-Protected Technical Overview** | Corporate domain verified (`VERIFICATION_CHECKLIST.md`) + **Mutual NDA (MNDA) Executed** + Discovery call completed | Data Room `01–11` (`PRODUCT_EXECUTIVE_BRIEF`, `ARCHITECTURE_AND_DIFFERENTIATORS`, `IP_OWNERSHIP_AND_BOUNDARY_SUMMARY`, `LICENSING_AND_SBOM_SUMMARY`, `RELEASE_SECURITY_SUMMARY`, `FINAL_TEST_REPORT`, `PERFORMANCE_BENCHMARKS`, `COMMERCIAL_BLOCKERS_REGISTER`), plus **Live Guided Localhost Screenshare** (`25-demo-sandbox`). | PDF/docs stamped with buyer company name & date footer; screen-share controlled by founder (no self-hosted remote code clone yet). | `10 Business Days` |
| **Level 3 — Controlled Source & Technical Audit** | Genuine acquisition intent + verified budget authority (`Tier 1/2` M&A or CTO sponsor) + signed MNDA + Alignment on Deal Option Band | Time-limited read-only inspection of **`creator-engine-v1.0.0-RC.1.zip`** (`335` clean-room files, `0` `@hatch`, `0` internal commercial docs, `0` DBs/secrets) via SHA-256 verified private access link or live technical walkthrough. | Recipient-specific SHA-256 checksum & watermarked manifest header (`LICENSE-EVALUATION-ONLY.txt` prohibiting reproduction, benchmarking publication, or competing internal build prior to closing). Access expires automatically after **7–10 days**. | `7–10 Business Days` |
| **Level 4 — Final Legal, Financial & Handover Diligence** | Signed **Letter of Intent (LOI)** + Proof of Funds / Corporate Signatory Verification (`56-buyer-verification`) | Executed Founder IP Assignment Deed (`CB-05`), verified LGPL runtime test logs (`CB-01..03`), final APA Schedule A (Included Assets) & Schedule B (UniEraX Excluded Assets), and Escrow Instructions (`58-`). | Escrow/counsel-managed exchange only. Clean git bundle + CI runbook transferred **exclusively upon cleared closing funds**. | `14–21 Days (LOI Cap)` |

---

## 3. IP Protection Controls During Evaluation

1. **Evaluation-Only Terms Before Closing:** Level 3 code access requires written acknowledgment (in MNDA Addendum) that source inspection is strictly for M&A due diligence, granting **zero** commercial runtime or derivative rights unless an Asset Purchase Agreement closes and funds settle.
2. **Traceable Build Fingerprints:** Every Level 3 evaluation ZIP includes a unique `EVALUATION_MANIFEST.json` recording `buyer_company`, `authorized_recipient_email`, `issue_date_utc`, and `sha256` hash.
3. **Hard Separation of Unrelated UniEraX Products:** Level 3 inspection archive is generated strictly from the clean-room exporter (`scripts/package_release_rc.py` / verified clean-room whitelist) — physically incapable of bundling UniEraX parent projects or quarantined directories.
