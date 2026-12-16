# Creator Engine — Build-vs-Buy Engineering Value Analysis (`acquisition/51-build-versus-buy/`)

**Evaluation Date:** 2026-12-16  
**Audited Codebase:** `Creator Engine v1.0.0-RC.1` (`144` core clean-room files = `24,554 LOC`; `0` `@hatch` legacy imports; `358`-component CycloneDX SBOM)  
**Purpose:** Provide prospective technical buyers (`CTO`, `VP of Engineering`, `CorpDev`) with an objective, unexaggerated estimate of the engineering effort, calendar delay, and integration risk eliminated by acquiring Creator Engine versus building equivalent capabilities internally.

---

## 1. Component-by-Component Build-vs-Buy Matrix

| Subsystem | Verified Implementation in Creator Engine | Team Required to Rebuild Clean-Room | Est. Engineering Hours | Calendar Time (3-Eng Squad) | Technical Complexity & Hidden Trap Avoided |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **1. `SceneGraph v1.0` & 5-Stage Reflow Solver** | `engines/reflow/` (`scene_graph.py`, `reflow_solver.py`) + `packages/scene-engine` (Python/TS schema parity, deterministic SHA-256 scene hash, `$dna.*` token resolution, 4 aspect ratios + safe zones) | 1 Graphics/Canvas Eng + 1 Backend Eng | `240 – 300 hrs` | `4 – 6 weeks` | Avoiding divergence between frontend canvas state and backend SVG/PNG/PDF renderer (`compute_scene_hash` + shared schema prevents layout drift). |
| **2. `BrandDNA v1.0` & Explainable `QualityGate`** | `engines/quality/brand_dna.py` + `packages/brand-engine` (WCAG contrast, hex palette enforcement, lexical restriction scan, logo constraints, severity scores) | 1 Full-Stack Eng | `140 – 180 hrs` | `2 – 3 weeks` | Turning subjective PDF brand guidelines into machine-readable deterministic rule validators rather than flaky LLM "vibe checks". |
| **3. Creative Production DAG & Batch Automation** | `engines/campaign/` (`workflow_engine.py`, `batch_engine.py`, `factory.py`) + SQLAlchemy persistence (`WorkflowRun`, `BatchJob`, `BatchItem`) | 1 Distributed Systems / Backend Eng | `180 – 230 hrs` | `3 – 4 weeks` | Handling partial DAG failures (`retry-from-step`), cancellation flags, per-row CSV/JSON variable errors, and traceable ZIP artifact manifests. |
| **4. Multi-Format Rendering, Audio & Video Pipeline** | `engines/rendering/` + `audio_processor.py` + `video_composer.py` + `ffmpeg_runtime.py` (`SVG`, `PNG`, `JPEG`, `PDF`, `WAV` waveforms, `WebM` VP9/Opus + active crop) | 1 Media Systems / FFmpeg Eng | `200 – 260 hrs` | `4 – 5 weeks` | Building clean subprocess isolation, safe media timeouts, probe/codec discovery, and separating GPL vs LGPL FFmpeg execution checks (`MEDIA_REQUIRE_LGPL`). |
| **5. FastAPI Backend, Auth Security & 39-Table Schema** | `apps/api/` + `database/alembic/versions/0001..0003` (Argon2id, JWT HS256/512 revocation, 5-role workspace RBAC, traversal-safe storage, `AI provider_registry`) | 1 Senior Backend/Security Eng | `220 – 280 hrs` | `4 – 5 weeks` | Preventing IDOR, path traversal, and prompt-injection/fake-AI bugs; clean Alembic schema parity across SQLite and PostgreSQL. |
| **6. Clean-Room Unified Studio UI & Monorepo SDK** | `apps/studio/` (`2,805 LOC`, 9 live tabs, dark/light themes, `Ctrl+K`) + `@creator-engine/{shared-contracts,brand-engine,scene-engine,sdk}` | 1 Senior Frontend / TS Eng | `220 – 280 hrs` | `4 – 5 weeks` | Eliminating glue boilerplate between canvas interaction, multi-panel production controls, and typed REST client contracts. |
| **7. Automated Test Matrix, SBOM & Audit Tooling** | `tests/` (`3,434 LOC`: `48 passed, 1 skipped` pytest + `93` JS runner tests + 10-run soak test), CycloneDX 1.5 SBOMs, `create_acquisition_demo.py` | QA / Security / Release Eng | `120 – 160 hrs` | `2 – 3 weeks` | Proving tenant isolation (`test_security_matrix.py`), clean-install reproducibility, and dependency license provenance to enterprise buyers. |
| **TOTAL REBUILD SCOPE** | **`144` core files (`24,554 LOC`) verified** | **3–4 FTE Squad + Security/QA** | **`1,320 – 1,690 hrs`** | **~4.5 – 6.5 Months** *(incl. integration & QA)* | **Calendar delay avoided:** 2 full product quarters + hiring/onboarding lag |

---

## 2. Realistic Engineering Cost Comparison (Conservative)

| Buyer Engineering Profile | Blended Hourly Fully Loaded Rate | Equivalent Internal Rebuild Cost | Typical Post-Clearance CE Asset Ask (`$75K–$125K`) | Net Time & Capital Arbitrage |
| :--- | :---: | :---: | :---: | :--- |
| **US / Western Europe Mid-Market Tech Team** | `$85 – $125 / hr` | **`$112,200 – $211,250`** | `$75,000 – $125,000` | Saves **4–6 months** calendar time + up to `~$85K` dev spend |
| **Tier-1 US Coastal Enterprise Engineering** | `$135 – $175 / hr` | **`$178,200 – $295,750`** | `$75,000 – $125,000` | Saves **2 quarters** GTM delay + `~40%–65%` direct payroll |
| **Global Distributed / Nearshore Team** | `$50 – $75 / hr` | **`$66,000 – $126,750`** | `$50,000 – $95,000` | Marginal cash advantage smaller; main value is **instant working architecture & test suite** |

---

## 3. Honest Assessment: When Internal Development Wins Over Buying Creator Engine

Intellectual honesty improves credibility with seasoned CTOs during technical diligence. A prospective buyer **should build internally (and pass on acquiring Creator Engine)** if ANY of the following apply:

1. **Pure Generative AI Video/Diffusion Core Is Their Differentiator:** Creator Engine does **not** contain proprietary foundational diffusion weights or text-to-video models; buyers seeking ML model IP rather than deterministic brand/scene/workflow infrastructure gain little here.
2. **Deep Legacy Stack Mismatch (e.g., Pure C++/Rust/Java/Go Monolith Only):** If a buyer strictly prohibits Python/FastAPI microservices or React/TypeScript tooling inside their environment, porting `24,554 LOC` across languages erodes much of the time-to-market advantage.
3. **Hyper-Scale Tech Giant With Existing Internal Canvas Teams (`Adobe`, `Canva`):** Companies with 500+ graphics/canvas engineers generally build natively inside proprietary C++/WebGL/Wasm engines unless acquiring specific teams, patents, or an immediate market customer base (which Creator Engine currently lacks at `$0 ARR`).
4. **Heavy Direct Social Auto-Publishing or Real-Time Multiplayer Figma-Class Editing Required Day 1:** Creator Engine has single-editor versioned concurrency (`SceneRevision`) + RBAC review gates and local ZIP/artifact export — **not** CRDT multi-cursor WebSocket collaboration or Meta/TikTok/LinkedIn OAuth posting integrations.
5. **Buyer Refuses Pre-Closing Legal Resolution of Open `CB-01..CB-05` Gates:** Until buyer supplies LGPL FFmpeg (`CB-01`) + clears Python media wheels (`CB-03`) and UniEraX executes clean IP Assignment (`CB-05`), risk-averse enterprise legal teams will reject external code ingestion.

---

## 4. When Buying Creator Engine Is Clearly Superior to Building

Acquiring Creator Engine delivers immediate engineering leverage for **Category A/B/C/D mid-market software vendors (`80–1,000` employees)** that already distribute DAM, brand guidelines, ad feeds, or agency SaaS and want an **independently owned, clean-room Python + TypeScript studio, SceneGraph reflow engine, BrandDNA validator, and batch campaign factory** ready to integrate in **4–10 weeks** rather than burning 5–6 months of core product roadmap.
