# Creator Engine — Non-Binding Legal Draft Checklists & Due Diligence Schedules

> **CRITICAL LEGAL DISCLAIMER:** All checklists, schedules, and discussion points below are **NON-BINDING OPERATIONAL DRAFTS** prepared strictly to brief qualified M&A and Intellectual Property counsel. **They do NOT constitute legal advice, binding contracts, or execution-ready agreements.** Engage licensed legal counsel prior to issuing any MNDA, LOI, IP Assignment Deed, or Asset Purchase Agreement (APA).

---

## 1. Mutual Non-Disclosure Agreement (`MNDA`) Discussion Points
- **Parties:** UniEraX (Disclosing Party / Seller) & `[Buyer Legal Entity]` (Receiving Party).
- **Confidential Information Scope:** Non-public Stage-3 engineering artifacts, clean-room source code review snapshots, architectural algorithms (`engines/reflow`, `engines/quality`, `workflow_engine`), SBOM audit disclosures, and commercial transaction terms.
- **Explicit Restrictions:** Strict prohibition on reverse-engineering, training AI models on disclosed source code, extracting proprietary layout/rule algorithms if no APA closes, or soliciting UniEraX personnel.
- **Permitted Purpose & Destruction:** Limited strictly to evaluating a potential acquisition of Creator Engine (`v1.0.0-RC.1`); mandatory purge/return certification within `14 days` if talks end.
- **Term:** `2–3 years` general confidentiality (`5 years` / perpetual for trade secrets).

---

## 2. Buyer Stage-3 Due Diligence Request Checklist (Prepared Responses)

| DD Domain | Buyer Standard Request | Prepared Data Room Artifact |
| :--- | :--- | :--- |
| **Technical & Architecture** | Architecture diagram, DB schema, extension points, tech debt | `02-technical-architecture/`, `docs/BUYER_HANDOVER_GUIDE.md`, `database/alembic/versions/` |
| **Security & Privacy** | Auth implementation, tenant isolation tests, vulnerability scan | `05-security-audit/`, `tests/test_security_matrix.py`, `npm audit` (`0` vulns) |
| **QA & Stability** | Automated test coverage, E2E evidence, memory/soak logs | `06-testing-evidence/`, `07-performance-benchmarks/`, `tests/test_day7_release_candidate.py` |
| **IP & Provenance** | Chain of title, founder/contractor deeds, clean-room boundary | `03-intellectual-property/`, `docs/INTELLECTUAL_PROPERTY_REGISTER.md` *(Note: Signed Founder IP Assignment Deed required pre-close, `CB-05`)* |
| **OSS & Media Licensing** | Full CycloneDX SBOM, copyleft checks, codec patent disclosure | `04-licensing-compliance/`, `SBOM_RELEASE_RC1.cdx.json` (`358` components), `THIRD_PARTY_NOTICES.md`, `docs/COMMERCIAL_BLOCKERS.md` |
| **Build & Portability** | Clean-install verification from empty folder | `09-deployment-handover/`, `INSTALLATION.md`, `scripts/build_release_rc.py` |

---

## 3. Software Asset Inventory & IP Transfer Schedule (Draft APA Schedule A & B)

### Schedule A — Agreed Assets Included in Exclusive Transfer
1. **Frontend Studio & Brand-Safe Contracts:** `apps/studio/`, `apps/dashboard/` (route-split legacy shell where requested), `apps/website/`, `packages/shared-contracts/`, `packages/scene-engine/`, `packages/brand-engine/`, `packages/sdk/`.
2. **Backend API & Worker Services:** `apps/api/`, `apps/worker/`, `database/alembic/` (`0001..0003` migrations).
3. **Proprietary Core Engines:** `engines/reflow/`, `engines/quality/`, `engines/campaign/`, `engines/intelligence/`, `engines/rendering/`, `engines/clipping/`, `engines/audio_analysis/`, `engines/scene_analysis/`.
4. **Tests, Scripts & Handover Collateral:** `tests/`, `scripts/`, `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md`, `TROUBLESHOOTING.md`, `CHANGELOG.md`, `docs/`, `acquisition/01..11/` (`v1.0.0-RC.1` technical room).

### Schedule B — Excluded Assets (Explicitly Retained by UniEraX / Excluded)
1. **Parent Brand & Other Products:** `UniEraX` name, logo, domains, and all remaining six commercial products, internal R&D AI agents, and unrelated client workspaces.
2. **Quarantined Legacy Module (`CB-04`):** `apps/brand-studio/` (legacy SDK & database files) — excluded permanently unless separate written upstream assignment rights are secured.
3. **Host Restricted Binaries (`CB-01`):** Local developer GPLv3 FFmpeg executables.
4. **Private Local State & Secrets:** Private repository development SQLite databases, backups, local `.env` files, personal API keys.

---

## 4. Third-Party License Disclosure Schedule (Pre-Close Checklist)
- Buyer accepts upstream permissive OSS dependencies (`MIT`, `BSD-3`, `Apache-2.0`, `PSF`, plus `jszip` MIT election) per `SBOM_RELEASE_RC1.cdx.json` and preserves notices in `THIRD_PARTY_NOTICES.md`.
- Buyer assumes ongoing codec/runtime deployment compliance (`CB-01`: supply audited **LGPLv2.1+** FFmpeg with `MEDIA_REQUIRE_LGPL=true`; `CB-02`: choose royalty-free **WebM VP9 + Opus** default vs buyer-licensed H.264/OpenH264; `CB-03`: counsel audit of `av`/`opencv-python` native wheel DLLs prior to frozen distribution).

---

## 5. Letter of Intent (`LOI`) & APA Key Discussion Points (For Counsel Drafting)
1. **Transaction Structure:** Asset Purchase (`Option A`, `B`, or `C`) free and clear of liens/encumbrances upon executed Founder IP Assignment Deed (`CB-05`).
2. **Purchase Price & Escrow:** Cash consideration settled via independent escrow; optional `80%/20%` close vs `30–60 day` technical handover milestone release (`Option C`).
3. **Technical Handover & Transition Support Scope:** Exact hour cap (e.g., up to `40–60` engineering hours over `30–60` days), covering clean deployment, PostgreSQL/Celery architecture walk-through, and LGPL CI setup (`BUYER_HANDOVER_GUIDE.md`), excluding bespoke feature development.
4. **Representations, Warranties & Seller Liability Cap:** Standard clean-title warranty for UniEraX-authored files (`144` core files), explicit transparency carve-out acknowledging pre-revenue status (`$0 ARR`) and disclosed `CB-01..CB-07` registers, with total indemnity capped strictly at received purchase consideration.
5. **Post-Close Code Purge / Non-Compete:** Upon final payment clearance, Seller certifies non-distribution of exclusive Creator Engine core files (and agrees to narrow non-compete scoped specifically to Creator Engine's transferred niche if negotiated).
