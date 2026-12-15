# Creator Engine — Buyer Objection FAQ & Pricing Communication Rules

**Reference Standard:** Grounded strictly in verified engineering audits (`docs/FINAL_PRODUCT_AUDIT.md`, `docs/COMMERCIAL_BLOCKERS.md`, `acquisition/14-valuation-research/VALUATION_REPORT.md`). Never exaggerate revenue, adoption, originality, or licensing guarantees.

---

## PART I: 14 Evidence-Backed Responses to Buyer Objections (Section 17)

1. **Why should we acquire instead of building internally?**  
   Building `24,554 LOC` across 1:1 Python/TS `SceneGraph`, deterministic `BrandDNA QualityGate`, 7-step Workflow DAG, CSV Batch Engine, Argon2id/RBAC security, and verified SVG/PNG/PDF/WAV/WebM exports takes ~1,320–1,690 engineering hours (`$79.2K–$160.6K` mid-market / `$158.4K–$270.4K` Tier-1 payroll) and 4–6 months of integration risk. Acquiring verified clean-room IP puts your engineering team in Stage-3 testing immediately.
2. **Is Creator Engine already generating revenue?**  
   No — **`$0 ARR`**. It was engineered from inception as an internal, transferable IP asset rather than a consumer SaaS funnel, and is priced as a build-vs-buy R&D accelerator rather than a revenue multiple.
3. **Does it have existing customers?**  
   No paying commercial customers today (`0`). All workflows, `10/10` soak tests, and live browser QA runs execute cleanly on deterministic synthetic workspaces.
4. **What exactly is proprietary?**  
   The clean-room `144` source/test files across `apps/studio`, `apps/api`, `apps/worker`, `engines/{reflow,quality,campaign,intelligence,rendering}`, `packages/@creator-engine/*`, and `database/alembic/` (`0001..0003`) — all subject to formal Founder IP Assignment Deed execution at close (`CB-05`).
5. **Which technologies are third-party?**  
   Standard permissive OSS stacks (`React 18`, `Vite 6`, `FastAPI`, `SQLAlchemy`, `Pydantic`, `OpenCV`, `NumPy`, `jszip` MIT option) inventoried completely in `SBOM_RELEASE_RC1.cdx.json` (`358` components) and `THIRD_PARTY_NOTICES.md`, plus external CLI FFmpeg invocation.
6. **How mature is the software?**  
   Verified as an **Internal Release Candidate (`v1.0.0-RC.1`)**: `48 passed, 1 skipped` pytest (`0` failed), `4/4` Vite builds, `93/93` JS runner tests, Scenarios A–D verified end-to-end. Partial scopes (`Image Studio` brush/drag-crop UI) are transparently disclosed rather than masked.
7. **Can we install and run it independently of UniEraX?**  
   Yes. Fresh archive extraction into an empty folder passed `npm ci --prefer-offline`, `typecheck:studio`, `build:studio`, Alembic `0001..0003`, and end-to-end rendering (`CLEAN_INSTALL_VERIFIED=TRUE`). Zero shared runtime dependencies exist with UniEraX parent products.
8. **How difficult is integration into our product?**  
   Modular by design: `@creator-engine/*` TypeScript SDKs + FastAPI REST v1 endpoints support standalone white-label deployment (`DEFAULT_WHITE_LABEL_CONFIG`) or headless `Option B` core engine extraction (`BUYER_HANDOVER_GUIDE.md`).
9. **What are the licensing restrictions (`CB-01..CB-03`)?**  
   Host GPLv3 FFmpeg is excluded from distribution; the runtime enforces configurable `FFMPEG_PATH` + `MEDIA_REQUIRE_LGPL=true` and defaults video export to royalty-free WebM (`libvpx-vp9` / `libopus`). Python native media wheel DLLs (`av`, `opencv-python`) are flagged explicitly for buyer counsel review before frozen binary packaging.
10. **How secure is the application?**  
    Argon2id password hashing, HS256/512 JWT validation + `RevokedToken` table, server-enforced workspace RBAC (`get_user_workspace_role`), scoped storage path traversal guards, magic-byte upload validation, and `0` npm vulnerabilities (`SECURITY_HARDENING_REPORT.md`). Never claimed invulnerable — standard enterprise pen-testing recommended before public cloud exposure.
11. **What maintenance or scaling engineering is required post-acquisition?**  
    Deploying PostgreSQL via `DATABASE_URL`, swapping dev FFmpeg to your audited LGPLv2.1+ binary, installing Playwright Chromium in online CI, and extracting synchronous `/batch/execute` / `/media/compose-timeline` loops into Celery/ARQ + Redis workers for heavy multi-tenant traffic.
12. **Why is the product being sold?**  
    UniEraX follows a deliberate Build-to-Sell capital strategy: divesting Creator Engine independently helps fund UniEraX's official company launch and its separate commercial product lines without diluting equity prematurely.
13. **What does the purchase price include?**  
    Clean-room Creator Engine codebase (`Option A/B/C`), `@creator-engine/*` SDKs, 39-table schemas, automated test suite, CycloneDX BOM, technical docs, and optional capped 30–60 day handover (`Option C`). Excludes UniEraX parent IP, other products, private DBs, and quarantined legacy code (`CB-04`).
14. **Is technical transition support available?**  
    Yes — structured 30-to-60 day engineering handover (`Option C`) covering deployment, worker extraction guidance, and SDK architecture sessions.

---

## PART II: Confidential Pricing Communication Rules (Section 18)

- **Hard Confidentiality Rule:** **NEVER reveal the owner's internal `$50,000` minimum acceptable reserve**, internal discount percentages (`VALUATION_REPORT.md`), or unapproved counteroffers. Zero final prices may be quoted without explicit owner authorization.
- **Scenario Response Guide:**
  - *Initial Pricing Inquiries:* *"Pricing tracks clean-room IP build-vs-buy replacement scope (`Option A` complete asset vs `Option B` core engine carve-out vs `Option C` + handover TSA) rather than revenue multiples. Let's confirm technical fit in a 20-minute sandbox demo first so any proposal matches exact scope."*
  - *Valuation Justification Inquiries:* Cite `Method A` documented code scope (`1,320–1,690` hrs across `24,554 LOC` verified) and 4–6 month schedule acceleration **explicitly noting replacement cost is a reference input, NOT guaranteed market value, and avoiding unproven financial ROI guarantees**.
  - *Partial (`Option B`) vs Full (`Option A/C`) Inquiries:* Frame `Option B` (core `BrandDNA` + `SceneGraph` + `WorkflowDAG`/`Batch` IP) as lower integration friction for large DAM portals, whereas `Option A/C` delivers the full turnkey white-label Studio + transition onboarding.
