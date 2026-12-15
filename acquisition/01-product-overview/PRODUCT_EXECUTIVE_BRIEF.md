# Creator Engine — Product Executive Brief

**Target Version:** `v1.0.0-RC.1` (Internal Release Candidate)  
**Product Category:** Brand-Governed Creative Automation Infrastructure

## 1. What Creator Engine Is
Creator Engine is a modular, multi-tenant creative production system combining a canonical intermediate scene format (`SceneGraph v1.0`), deterministic brand constraint governance (`BrandDNA v1.0` & `QualityGate`), a 7-step production DAG (`workflow_engine`), CSV/JSON bulk creative rendering (`batch_engine`), deterministic vector/raster/PDF/ZIP exporters, FFmpeg-configurable video/audio timeline processing, and a provider-independent AI writing layer (`deterministic`, `ollama`, `byok`, `gemini`).

## 2. Problem Solved
Most marketing AI wrappers produce uneditable flat images or ignore brand fonts, colors, WCAG contrast, and platform UI safe zones. Creator Engine enforces brand rules mechanically before rendering, outputs editable multi-layer `SceneGraph` documents with revision history, and reflows single designs cleanly across `1:1`, `4:5`, `9:16`, `16:9`, and `1.91:1`.

## 3. Applicable Acquirer Profiles
- Creative & design automation software vendors needing an API-first SceneGraph + BrandDNA engine
- Marketing technology platforms adding batch localized campaign rendering
- Digital agencies automating brand-compliant social/video variants at zero per-render AI token cost
- AI infrastructure platforms looking to wrap generative copy/media with deterministic layout & compliance guardrails

## 4. Verified Maturity & Scope Boundaries
- Classified strictly as an **Internal Release Candidate**: all core clean-room pipelines pass automated + live browser tests offline, while external distribution remains gated on commercial legal review (`docs/COMMERCIAL_BLOCKERS.md`).
- Zero external customer metrics, revenue, or speculative valuation claims are asserted.
