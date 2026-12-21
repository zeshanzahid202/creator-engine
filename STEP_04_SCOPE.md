# STEP 04 — Deep Research & Release Scope Freeze

**Step:** 04 — Deep official feature/component research and freeze release scope  
**Status:** `REVIEW REQUIRED` (awaiting founder `APPROVE STEP 05`)  
**Previous Approval:** Founder `APPROVE STEP 04` (2026-12-21)  
**Branch:** `dev/acquisition-mvp`  
**Dependencies Installed in Step 04:** **0** (strictly prohibited by Step 04 rules)  
**Expenditure:** PKR 0  

---

## 1. Frozen Release Scope Tiers

### Tier P0 — Mandatory Core Release Criteria (Local-First, PKR 0)
- **ATELIER Design System & Unified Shell (Steps 05–07):** Approved Editorial/Expression/Precision tokens, independent studio entry, `.ceproj` project round-trip.
- **Core Authoring & Asset Pipelines (Steps 08–18):**
  - Unified Asset Library (working PNG/SVG/WAV previews, favorites, project import, license manifest)
  - TypeVault offline font cache & license preservation
  - Provider Vault (encrypted Fernet storage, truthful 6-state badges, explicit user opt-in)
  - Universal Creator Copilot (contextual `studio_context`, `use_live_ai`, history, confirmation gates)
  - Design Studio (SceneGraph v1.0, Konva, reflow, SVG/PNG/JPEG/PDF/ZIP export)
  - Image Studio (non-destructive stack, crop/filters/LUTs, PNG/JPEG/WebP export)
  - Video Studio (SQLite-persisted multi-track timeline, FFmpeg `vp9`+`opus` export)
  - Clipping Studio (Faster-Whisper / PySceneDetect + batch slice export)
  - Audio Studio (WaveSurfer WAV DSP/mix/export)

### Tier P1 — Professional Quality & Platform Completeness
- **Vector Illustration & Standalone Animation (Steps 13, 18):** Bézier path editing, booleans, decoupled Animation Studio documents.
- **Writing, BrandDNA, Campaign Factory, Starter Packs, Automation & Review (Steps 20–26):** Multi-page docs/presentations, 60 templates / 40 images / 12 stock videos / 24 WAV loops, visual DAG canvas, CSV batch, offline publishing calendar, workspace analytics, revision-bound review.
- **Developer Platform & Hardening (Steps 27–29):** 100% OpenAPI -> TS SDK coverage, Python SDK, CLI, signed webhooks, performance budget (<=8s cold start, <=250 kB gzip initial route), LGPL FFmpeg compliance & Windows NSIS candidate.

### Tier P2 — Externally Blocked / Credential-Dependent (Explicitly Classified `BLOCKED EXTERNAL`)
- **AI Video Generation (`4. AI Video Studio`):** ComfyUI/Veo/Runway require user/operator keys or 16 GB+ VRAM GPU.
- **Live Cloud LLMs & TTS:** Gemini, Groq, OpenRouter, Hugging Face, ElevenLabs require user-supplied BYOK keys.
- **Live Social OAuth Publishing & Insights:** YouTube, Meta, LinkedIn, TikTok require approved OAuth apps & user consent.
- **Pexels Stock Integration:** Remains `DISABLED` by policy until owner authorization.

---

## 2. Deliverables Created in Step 04

- [`docs/COMPLETE_FEATURE_MATRIX.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/COMPLETE_FEATURE_MATRIX.md) — User-operation matrix across all 24 capability groups with shortcuts, formats, offline behavior, benchmark URLs, and test IDs.
- [`docs/DEPENDENCY_REVIEW.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/DEPENDENCY_REVIEW.md) — Verified license, version, and redistribution audit (including `konva`, `wavesurfer.js`, `@xyflow/react`, FFmpeg GPLv3, and PyAV alerts).
- [`audit_evidence/step-04/README.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/audit_evidence/step-04/README.md) — Step 04 evidence index.
- [`docs/MASTER_EXECUTION_TRACKER.md`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/MASTER_EXECUTION_TRACKER.md) — Updated (`STEP 03` -> `ACCEPTED`, `STEP 04` -> `REVIEW REQUIRED`).
