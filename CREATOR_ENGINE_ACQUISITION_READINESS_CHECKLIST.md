# CREATOR ENGINE — ACQUISITION READINESS CHECKLIST & HANDOVER PACKAGE

**Document Version:** 1.0  
**Date:** December 7, 2026  
**Status:** Planning Only — Master Gate Specification Before Buyer Outreach

---

## 1. Objective Go / No-Go Acquisition Readiness Gates

**Rule:** Creator Engine MUST NOT be pitched for exclusive acquisition until **100% of Gates 1 through 4** below pass with reproducible, logged evidence.

### Gate 1: Security & Multi-Tenant Isolation Gate (Zero Critical / Zero High)
- [ ] **Auth Integrity:** `verify_signature: False` removed; `alg: none`, wrong-secret, and expired JWTs rejected with `HTTP 401`.
- [ ] **Password & Session Security:** Argon2id password hashing active; wrong password returns `HTTP 401`; `/auth/logout` revokes refresh token; `AUTH_ALLOW_LOCAL_DEV_BYPASS` removed from runtime.
- [ ] **No Brand Studio Auth Bypass:** `"Acting as"` dropdown removed; every mutation and read requires valid Bearer JWT or scoped API key (`ce_live_*`).
- [ ] **Multi-Tenant Isolation:** Cross-tenant IDOR test suite passes (`HTTP 403`) across 100% of `/projects`, `/media`, `/clipping`, `/brands`, `/campaigns`, `/renders`, `/exports`, and `/jobs` endpoints.
- [ ] **Postgres RLS Verified:** Automated test against local PostgreSQL 16 Docker container confirms RLS prevents cross-tenant `SELECT`/`INSERT`/`UPDATE`/`DELETE` on every tenant table.
- [ ] **Blob & Upload Security:** `/blobs` public static mount deleted; magic-byte validation active on all image/video uploads; `realpath` path containment enforced; CSV formula injection neutralized; rate limiting active.
- [ ] **Dependency Vulnerability Scan:** `npm audit` (0 High/Critical) and `pip-audit` (0 Critical/High) clean.

### Gate 2: Functionality & Reliability Gate
- [ ] **Zero Broken Boots:** `npm run typecheck`, `vite build`, FastAPI boot, Worker boot, and `docker compose up` all succeed with exit code `0`.
- [ ] **Zero Mock Studios in Production Nav:** All 10 fake dashboard views quarantined/removed; 0 `window.alert`/`confirm` placeholders; 0 dead CTA buttons.
- [ ] **Real Whisper & Explicit Errors:** `DeterministicFallbackProvider` deleted; `faster-whisper` `tiny.en` transcribes real speech audio accurately and fails cleanly on silent/invalid audio.
- [ ] **Cross-Modal Campaign Factory E2E:** Single brief + Brand DNA + source video generates multi-format editable scenes (`1:1`, `4:5`, `9:16`, `16:9`) + reframed captioned video clips -> passes `QualityGate v1.0` -> batch renders server-side PNGs + MP4s -> review approval binds SHA-256 -> exports valid ZIP with `manifest.json`.
- [ ] **UI/UX & Accessibility:** Light and Dark modes pass WCAG AA contrast; responsive mobile (`390px`) & desktop (`1440px`) render without clipping/overflow; modals support `Esc` & `role="dialog"`.

### Gate 3: Performance & Reproducible Benchmark Gate
- [ ] **Bundle Size:** Initial JS chunk `< 300 KB` (lazy-loaded studios).
- [ ] **BM-1 (Cross-Format Reflow):** `>= 98.0%` zero-collision / zero-overflow pass rate across 1,000 reflowed scenes (`200` masters x `5` ratios).
- [ ] **BM-2 (Quality Gate Accuracy):** `100%` recall on 100 seeded Brand DNA / WCAG / safe-zone violations.
- [ ] **BM-3 (Active Video Reframe):** `>= 90%` active-speaker containment inside `9:16` crop across 10 multi-shot test clips at `< 1.0x` real-time CPU speed.
- [ ] **BM-4 (Zero-Cloud Batch Cost):** 10-deliverable campaign (8 PNGs + 2 captioned 9:16 MP4s) renders in `< 60s` on 4-core/8GB hardware at **`$0.00` external API cost**.

### Gate 4: IP Provenance, Licensing & Transferability Gate
- [ ] **Clean Git History:** Standalone `.git` repository with structured commit history and zero unrelated UniEraX product references or personal founder emails/names.
- [ ] **LGPL FFmpeg Compliance:** Default render profile uses LGPL FFmpeg + `libopenh264`; zero GPL/AGPL code in app runtime or Docker images.
- [ ] **Zero Hatch & Unsplash Artifacts:** Zero `@hatch/*` imports/junctions; zero `images.unsplash.com` URLs; Hatch export ownership terms archived.
- [ ] **Complete SBOM & Notices:** `SBOM.cdx.json` + accurate `THIRD_PARTY_NOTICES.md` (explicit MIT election for `jszip`, OFL-1.1 for fonts, LGPL/BSD/Apache notices).
- [ ] **Embeddable SDK Proof:** Working sample host application demonstrating `<CreatorSceneEditor />` + `@creator-engine/sdk` integration in `< 50` lines of integration code.
- [ ] **External Validation (Recommended Before Price Negotiation):** 2–3 documented pilot/design-partner integrations or feedback letters validating embeddability.

---

## 2. Complete Source-Code & Intellectual Property Handover Package (Buyer Data Room)

When entering acquisition due diligence, prepare the following verified bundle:

```text
CREATOR-ENGINE-HANDOVER-DATA-ROOM/
├── 01_SOURCE_REPOSITORY/
│   ├── creator-engine-git-bundle.bundle     # Full standalone Git history
│   ├── infrastructure/docker-compose.yml    # 1-command reproducible local/cloud boot
│   └── config/brand.example.json            # White-label configuration template
├── 02_TECHNICAL_DOCUMENTATION/
│   ├── ARCHITECTURE.md                      # System, DB, Worker & Storage diagrams
│   ├── OPENAPI_v1.yaml                      # Machine-generated OpenAPI 3.1 spec
│   ├── SDK_INTEGRATION_GUIDE.md             # @creator-engine/sdk + Iframe postMessage + MCP docs
│   ├── SCENE_GRAPH_AND_BRAND_DNA_SPEC.md    # Formal SceneGraph v1.0 & BrandDNA v1.0 schemas
│   └── DEPLOYMENT_AND_RUNBOOK.md            # Env vars, Postgres RLS, S3/R2, backup/restore
├── 03_VERIFICATION_AND_BENCHMARKS/
│   ├── SECURITY_TEST_REPORT.md              # Automated auth, RBAC, IDOR, RLS, npm/pip audit logs
│   ├── E2E_TEST_RESULTS.md                  # Pytest + Playwright full-flow test logs
│   ├── BENCHMARK_DOSSIER.md                 # Reproducible BM-1..BM-4 methodology & logs
│   └── DEMO_WALKTHROUGH.mp4                 # Unedited local demo showing Brief -> SDK -> ZIP
├── 04_IP_AND_LICENSING_CHAIN/
│   ├── PROPRIETARY_LICENSE.txt              # Exclusive transferable IP declaration
│   ├── SBOM.cdx.json                        # CycloneDX SBOM (npm + PyPI + system binaries)
│   ├── THIRD_PARTY_NOTICES.md               # Verified licenses (MIT, Apache-2.0, BSD, LGPL, OFL)
│   ├── HATCH_EXPORT_RIGHTS_ARCHIVE.pdf      # Archived ToS proving clean title on Brand Studio origin
│   └── FOUNDER_IP_ASSIGNMENT_TEMPLATE.md    # Clean-room authorship & guardian/entity signing checklist
└── 05_COMMERCIAL_BUYER_BRIEF/
    ├── EXECUTIVE_TECH_BRIEF.pdf             # 2-page integration ROI & "Buy vs. Build" summary
    └── ACQUISITION_TRANSFER_CHECKLIST.md    # Escrow, domain/repo transfer, 30-day transition SLA
```

---

## 3. Legal & Transaction Readiness Notes (Pre-Outreach)

- **Escrow & Contracting:** Use reputable software M&A escrow (e.g., Escrow.com or buyer corporate counsel) with a structured Asset Purchase Agreement (APA), 14-day technical inspection window, and clear separation ensuring **zero rights** to UniEraX's parent brand or six other products are transferred.
- **Guardian / Entity Signatory Check:** Ensure whichever legal entity or guardian-assisted signatory executes the APA has verified KYC, tax registration, and cross-border remittance capability prior to signing any Letter of Intent (LOI).

---

## 4. Planning Phase Sign-Off

**Execution Status:** **PAUSED FOR FOUNDER APPROVAL.**  
No source files, databases, or configurations have been altered. Upon founder approval of these six planning documents, execution begins at **Week 1, Day 1** of [CREATOR_ENGINE_30_DAY_IMPLEMENTATION_PLAN.md](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_30_DAY_IMPLEMENTATION_PLAN.md).
