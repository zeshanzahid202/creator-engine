# Creator Engine — Custom Demonstrations & Meeting Playbook (`acquisition/49-custom-demonstrations/`)

**Purpose:** Actionable, zero-exaggeration execution playbook for conducting executive discovery calls, live sandbox product demonstrations, and technical architecture evaluations once Wave-1 outreach generates qualified meetings.  
**Demo Sandbox Location:** `acquisition/25-demo-sandbox/run-sandbox-demo.ps1` (localhost-only `127.0.0.1`, synthetic brand & CSV test data; verified clean `2026-12-16`).

---

## 1. Pre-Demo Preparation Checklist (15 Minutes Prior)

1. Verify `powershell -File acquisition/25-demo-sandbox/run-sandbox-demo.ps1` launches clean in an isolated database (`127.0.0.1:8000` API + `127.0.0.1:5173` Studio) and `scripts/create_acquisition_demo.py` succeeds without error.
2. Confirm clean-room identity only (`apps/studio`): close/hide `apps/dashboard` (mock tier) and `apps/brand-studio` (quarantined).
3. Verify `GET /api/v1/writing/ai-status` accurately reflects live environment (`deterministic_rule_engine` always active; Ollama/BYOK/Gemini explicitly shown as configured or offline — never imply offline mode is generative LLM).
4. Prepare browser screen share at `1440x900` dark theme (`apps/studio` clean canvas) and have sample exported folder (`renders/hero.svg`, `hero.png`, `hero.pdf`, `batch/*_bundle.zip`, `media/*.webm`, `media/*.wav`) ready to open natively.
5. Check `acquisition/56-buyer-verification/VERIFICATION_CHECKLIST.md` to confirm attendee corporate domain matches NDA/stage level (`Stage 1` = no source code sharing; `Stage 2` = localhost demo + architecture diagrams; `Stage 3 MNDA` = vetted source/diligence).

---

## 2. Five Buyer-Specific Custom Demonstration Tracks (Section 9)

### Track A — Creative Technology Companies (`Frontify`, `Bynder`, `Canto`, `Papirfly`, `Canva`)
- **Primary Problem Framed:** Enterprise brand portals and DAM systems hold guidelines as static PDFs and passive files; users export assets and break brand rules downstream in external editors.
- **Core Capabilities Emphasized:** `BrandDNA v1.0` machine-readable JSON + `QualityGate` explainable validation (contrast, palette tokens `$dna.color.*`, forbidden terms, logo slot constraints) + `SceneGraph v1.0` interactive canvas.
- **Demo Flow (`35 min`):**
  1. Show `Brand Studio` (`BrandDNAVersion` JSON + deterministic WCAG contrast check).
  2. Intentionally inject an off-palette color / restricted word into `Design Studio` & `Writing Studio` to trigger live blocking violations in `QualityGate`.
  3. Trigger `1:1 -> 9:16 -> 16:9` deterministic reflow without breaking `$dna.*` tokens or safe-zone boundaries.
- **Technical Proofs:** `@creator-engine/brand-engine`, `@creator-engine/scene-engine`, `engines/quality/brand_dna.py`, `engines/reflow/reflow_solver.py`.
- **Expected Buyer Questions:** "How do `$dna.*` tokens bind into our existing DAM asset IDs?" / "Can QualityGate run headless in CI/webhooks without React UI?" -> Answer: Yes via FastAPI `/api/v1/brands` & `/api/v1/scenes/{id}/validate` + TS SDK `@creator-engine/sdk`.

### Track B — AI & Creative Automation Platforms (`Smartly.io`, `Cloudinary`, `Photoroom`, `Storyteq`, `Abyssale`)
- **Primary Problem Framed:** Generating thousands of ad/catalog creatives via headless scripts creates brittle layouts, off-brand crops, and vendor-locked AI pipelines.
- **Core Capabilities Emphasized:** Stateful `Workflow DAG` (`retry-from-step`), `Batch Automation Engine` (CSV/JSON variable substitution -> bulk ZIP), deterministic `5-stage reflow`, and `Provider-Independent AI Registry` (`deterministic / Ollama / BYOK / Gemini`).
- **Demo Flow (`35 min`):**
  1. Inspect `WORKFLOW_DAG_STEPS` & trigger live DAG run; optionally demo step-failure recovery (`simulate_failure_step` + `retry` resuming without re-running completed stages).
  2. Upload 3-row CSV inside `Batch Automation` (`1:1`, `9:16`, `16:9`) -> open exported `*_bundle.zip` & rendered SVG/PNG files natively.
  3. Show `/api/v1/writing/ai-status` toggling transparently between deterministic and Ollama/BYOK modes.
- **Expected Buyer Questions:** "What happens if FFmpeg or an external LLM stalls?" -> Explicit timeout handling, `AIProviderUnavailableError`, and headless job retries.

### Track C — Marketing & Advertising Technology (`HubSpot`, `Channable`, `Acquia`, `Optimizely`, `Klaviyo`, `Wedia`)
- **Primary Problem Framed:** Campaign planners and product-feed platforms push briefs or CSV feeds out, then stall waiting days for designers to build multi-channel visual variants and gather approvals.
- **Core Capabilities Emphasized:** End-to-end **One-Click Campaign Factory** (`Brief -> BrandDNA -> CopyDocument -> Multi-Ratio SceneDocuments -> QualityGate -> ReviewRequest -> ZIP`), plus workspace RBAC (`owner/admin/editor/reviewer/viewer`).
- **Demo Flow (`30 min`):**
  1. Create a campaign inside `Campaign Studio` targeting `instagram_feed`, `tiktok`, and `linkedin`.
  2. Show linked editable `CopyDocument` + `SceneDocument` deliverables rendered simultaneously.
  3. Switch to `Collaboration & Review` tab to submit & approve a deliverable via RBAC-enforced endpoints.
- **Honest Gap Disclosure:** Point out cleanly that social OAuth direct auto-posting (`Meta/TikTok` live publish) is NOT built; system outputs verified ZIP campaign packs + JSON metadata manifests ready for the buyer's existing publishing bus.

### Track D — Digital Agencies & White-Label Providers (`The Brandtech Group`, `Vendasta`, `Media.Monks`, `Dept`, `GoHighLevel`)
- **Primary Problem Framed:** Agencies pay recurring SaaS seat taxes and lack multi-tenant white-label infrastructure they own outright inside client portals.
- **Core Capabilities Emphasized:** Standalone source ownership (`PKR 0` marginal runtime SaaS fees when using local Ollama/deterministic mode), `DEFAULT_WHITE_LABEL_CONFIG` (`@creator-engine/shared-contracts`), workspace-isolated PostgreSQL/SQLite RBAC + storage sandboxing, and embeddable `@creator-engine/*` SDK.
- **Demo Flow (`30 min`):**
  1. Walk through `packages/` monorepo (`shared-contracts`, `brand-engine`, `scene-engine`, `sdk`) + clean-install deployment (`docs/BUYER_HANDOVER_GUIDE.md`).
  2. Show multi-workspace switcher (`Tenant A` vs `Tenant B` isolation verified in `tests/test_security_matrix.py`).
  3. Show Audio Studio WAV extraction/waveform + WebM vertical `9:16` reframe export.

### Track E — Software Asset Acquirers / Tech Builders (`WebPros`, `Corel/Alludo`, `Inmagine/Pixlr`, `Descript`, `Wondershare`)
- **Primary Problem Framed:** Long engineering build timelines (12–18+ months) to architect a clean-room creative stack with modern schema migrations, SBOMs, and security controls.
- **Core Capabilities Emphasized:** Transferability & engineering hygiene: `144` clean-room files (`24,554 LOC`), `0` `@hatch` provenance contamination, CycloneDX 1.5 SBOM (`358` components), Argon2id + JWT + RBAC security matrix, Alembic migrations (`0001..0003`), `48 passed, 1 skipped` pytest + `93` JS tests.
- **Demo Flow (`40 min`):** Walk directly through the 7 signature engines, inspect the open `CB-01..CB-07` commercial blocker register transparently (`MEDIA_REQUIRE_LGPL=true`), and show how `create_acquisition_demo.py` validates every output format reproducibly in under 15 seconds.

---

## 3. Three Standardized Meeting Agendas (Section 10)

### 3.1 Executive Discovery Script (`20 Minutes`)
- **00–03 min (Context & Objective):** Confirm attendee role, clarify UniEraX's transaction structure (complete standalone asset/IP acquisition of Creator Engine; parent company excluded).
- **03–10 min (Buyer Gap Discovery — Ask Before Pitching):**
  1. "Where do brand consistency or multi-format creative bottlenecks currently stall in your workflow/product?"
  2. "Are your teams currently relying on manual Canva/Figma handoffs or headless renderers without a unified SceneGraph?"
  3. "How do you evaluate build-vs-buy timelines when adding governed template/campaign creation?"
- **10–16 min (Tailored Capability Alignment):** Map 2 verified Creator Engine pillars (`BrandDNA + QualityGate` or `SceneGraph + Batch DAG`) directly to stated gaps; watch `~75s` overview or quick 2-screen live click-through.
- **16–20 min (Qualification & Next Step):** Confirm internal technical sponsor, build/buy appetite, timeline, and whether a `35-min` custom product demo + Stage-2 architectural review makes sense.

### 3.2 Live Product Demonstration Script (`30–45 Minutes`)
- **00–05 min:** Architecture Overview (`apps/studio` React/TS + `packages/*` SDK + `apps/api` FastAPI + `engines/*`).
- **05–13 min:** **BrandDNA & QualityGate** (create/edit brand tokens, WCAG contrast auto-check, trigger blocking violation intentionally).
- **13–22 min:** **SceneGraph & Design Studio** (live edit, token swap, deterministic reflow `1:1 -> 9:16 -> 16:9`, SVG/PNG/PDF inspection).
- **22–31 min:** **Campaign Factory + Workflow DAG + Batch CSV** (trigger real batch/campaign generation, inspect ZIP outputs, demonstrate failure-step recovery).
- **31–38 min:** **Writing Studio, Audio/Video & Reviews** (AI provider status transparency, WAV normalization/waveform, WebM reframe, RBAC approval).
- **38–45 min:** **Honest Scope Boundaries & Q&A** (explicitly clarify missing AI diffusion/OAuth social publishing + `CB-01` LGPL FFmpeg buyer swap + next steps toward MNDA & Technical Evaluation).

### 3.3 Technical Architecture Evaluation Script (`45–60 Minutes` — Under NDA / Stage 2–3)
- **00–10 min:** Clean-Room Boundary & Provenance (`0` `@hatch` imports, `apps/brand-studio` quarantine, `creator-engine-v1.0.0-RC.1.zip` manifest, CycloneDX `358`-component SBOM).
- **10–22 min:** Data Model & Persistence (`alembic/versions/0001..0003`, SQLite/Postgres parity, `SceneDocument`/`SceneRevision`, `BrandDNAVersion`, `WorkflowRun`/`BatchJob`).
- **22–35 min:** Core Engines Walkthrough (`scene_graph.py`, `reflow_solver.py`, `brand_dna.py`, `workflow_engine.py`, `creative_renderer.py`, `ffmpeg_runtime.py`).
- **35–45 min:** Security Posture & Live Test Execution (`Argon2id`, JWT `RevokedToken`, 4-tenant IDOR isolation matrix, `resolve_safe_storage_path`, run `python -m pytest` + `node --test`).
- **45–60 min:** Integration Fit, Licensing Clearances (`CB-01..CB-07`), and Q&A.

---

## 4. Structured Post-Call Notes & CRM Capture Template

```markdown
# Buyer Meeting Record — [Company Name]
- **Date / Time (UTC):** YYYY-MM-DD HH:MM
- **Attendees & Verified Corporate Domains:** Name (Title) <email@company.com>
- **Meeting Type:** [ ] Discovery (20m)  [ ] Product Demo (35m)  [ ] Technical Eval (60m)
- **Stage Transition:** [ ] Discovery -> Demonstration / Technical Evaluation / Due Diligence / Closed-Lost

## 1. Stated Buyer Pain & Architectural Fit
- Top 2 problems stated in buyer's own words:
- Target integration point in buyer's stack:

## 2. Specific Technical Questions & Objections Raised
1. Q: ... | Answer / Evidence Sent: ...
2. Q: ... | Open Action Item: ...

## 3. Qualification Score Evidence Updates (Requires Written Proof)
- **Genuine Acquisition Intent (`0–20`):** Evidence observed ->
- **Decision-Making Authority (`0–15`):** Confirmed champion / sponsor ->
- **Confidentiality & Transaction Readiness (`0–10`):** NDA requested? M&A team looped in? ->

## 4. Mandatory Commitments & SLA (<24h)
- Follow-up email owner & deadline:
- Stage-appropriate materials permitted (`1` Public Brief / `2` NDA Pack / `3` Tech DD):
```
