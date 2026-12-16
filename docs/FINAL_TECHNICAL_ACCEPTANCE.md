# Creator Engine — Final Technical Acceptance Criteria & Defect Cure Schedule (`docs/FINAL_TECHNICAL_ACCEPTANCE.md`)

**Classification:** **DRAFT SCHEDULE FOR MUTUAL AGREEMENT — NOT UNILATERALLY BINDING** (`2026-12-16`)  
**Target Baseline:** `Creator Engine v1.0.0-RC.1` Clean-Room Deliverable Package  

---

## 1. Eighteen Proposed Objective Closing Acceptance Criteria (Section 19)

| # | Agreed Verification Criterion | Exact Verification Command / Evidence Standard |
| :-: | :--- | :--- |
| **1** | Source code matches agreed Git commit | `git rev-parse HEAD` & `RELEASE_MANIFEST.json` SHA match exact closing APA commit. |
| **2** | Release artifact checksums match | All hashes in `CHECKSUMS.sha256` pass `sha256sum -c` / `Get-FileHash -Algorithm SHA256` cleanly. |
| **3** | Approved source files are complete | Archive includes full clean-room core (`148` core files across `apps/studio`, `apps/api`, `apps/worker`, `engines/*`, `packages/*`, `database/*`, `tests/*`, `scripts/*`). |
| **4** | Required dependencies are documented | `apps/api/requirements.txt` (synced Day 12), `package.json`, `package-lock.json`, & `SBOM_RELEASE_RC1.cdx.json` reconcile cleanly. |
| **5** | Installation instructions are reproducible | Following `INSTALLATION.md` in an isolated clean directory installs cleanly & builds `apps/studio` (`5/5` strict `tsc` green). |
| **6** | Database initialization succeeds | Blank SQLite or PostgreSQL target initializes without dependency on local UniEraX data. |
| **7** | Database migrations execute successfully | `python -m alembic -c database/alembic/alembic.ini upgrade head` builds all `38` ORM / `39` SQLite runtime tables cleanly. |
| **8** | Agreed creative studios operate | `9` live studios inside `apps/studio` (`Design`, `Brand`, `Campaign`, `Writing`, `Assets`, `Video`, `Audio`, `Workflows/Batch`, `Reviews`) respond live (`80` API paths / `92` HTTP ops). |
| **9** | Agreed SceneGraph functionality operates | `node tests/test_ts_contracts.mjs` passes; deterministic 4-ratio reflow & `SceneRevision` snapshots persist and restore cleanly. |
| **10** | Agreed BrandDNA functionality operates | `BrandDNA v1.0` rules (`palette`, `WCAG contrast`, `restrictedWords`) evaluate & score live campaigns and copy (`QualityGate`). |
| **11** | Supported production workflows execute | Workflow DAG (`7` steps + retry/cancel), Batch CSV/JSON (`3/3`), and Campaign Factory run and recover across clean server restarts (`Scenario E`). |
| **12** | Agreed export formats generate valid files | Reproducible `create_acquisition_demo.py` / API exports produce valid readable `SVG`, `PNG`, `JPEG`, `PDF`, `WAV`, `WebM`, and checksummed `ZIP` bundles. |
| **13** | Known technical limitations are disclosed | `KNOWN_LIMITATIONS.md` & `ACQUISITION_RISK_REGISTER.md` openly record unimplemented features (`AI Video`, `Animation`, `Social OAuth`), partial UI tabs, and SQLite sync concurrency bounds. |
| **14** | Third-party software obligations are disclosed | `THIRD_PARTY_NOTICES.md`, `FINAL_LICENSE_DISCLOSURES.md`, & `SBOM_RELEASE_RC1.cdx.json` disclose `CB-01..03` (buyer LGPL FFmpeg, wheel DLLs, codec patents) & `CB-06`. |
| **15** | Technical documentation is delivered | `README.md`, `INSTALLATION.md`, `DEPLOYMENT.md`, `API-REFERENCE.md`, `DATABASE-SCHEMA.md`, `CREATIVE_ENGINE_ARCHITECTURE.md`, and `BUYER_HANDOVER_GUIDE.md` present and accurate. |
| **16** | Seller credentials are excluded | Secret scan returns `0` API keys, private `.env` files, or `storage/*.db*` inside transferred bundle. |
| **17** | Buyer-controlled configuration is supported | Buyer registers fresh admin user via `/auth/register`, sets fresh `SECRET_KEY` (`>=64` chars), & configures independent AI/FFmpeg paths without any UniEraX account. |
| **18** | Agreed transition documentation is complete | `TRANSITION_SUPPORT_OPTIONS.md` & `OWNERSHIP_TRANSFER_CHECKLIST.md` attached and understood. |

---

## 2. Objective Defect Resolution Procedure (`Closing Inspection Window`)
1. **Inspection Period (`[3–5]` Business Days):** Buyer runs the verification steps above on clean target infrastructure using an audited LGPL FFmpeg binary (`MEDIA_REQUIRE_LGPL=true`).
2. **Material Reproducible Defect Notice:** Only verifiable, reproducible failures of Criteria `1–17` *(excluding already-disclosed `KNOWN_LIMITATIONS.md` items or external buyer cloud infra bugs)* qualify as Acceptance Defects. Buyer submits exact reproduction steps + command logs in writing prior to expiration.
3. **Cure Window (`[5]` Business Days):** Seller delivers a targeted Git patch / hotfix archive addressing confirmed defects cleanly. Buyer re-verifies within `[2]` business days.
4. **Deemed Acceptance & Escrow Release:** Upon signed Acceptance Confirmation (or expiry of inspection window with zero open reproducible defects), Escrow/Settlement unconditionally completes. If an uncurable P0 delivery failure persists after cure window, Buyer recovers escrowed Closing Cash and destroys all temporary evaluation files under MNDA return-or-destroy terms.
