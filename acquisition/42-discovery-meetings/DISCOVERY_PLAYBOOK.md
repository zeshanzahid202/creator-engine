# Creator Engine — Buyer Discovery Meeting Playbook (`acquisition/42-discovery-meetings/`)

**Target Duration:** `25 Minutes` (`Stage 2 — Qualified Corporate Prospects Only`)  
**Security Boundary:** Run demonstrations exclusively from the isolated synthetic sandbox (`127.0.0.1:3015` via `acquisition/25-demo-sandbox/run-sandbox-demo.ps1`). **Never show repository secrets, local `.env` files, internal minimum `$50K` reserve, or full unredacted source trees.**

---

## 1. 25-Minute Discovery Call Agenda

| Minute | Phase | Objective & Key Actions |
| :---: | :--- | :--- |
| **0:00 – 3:00** | **1. Introductions & Guardrails** | Confirm attendees' corporate roles, state transparently that Creator Engine (`v1.0.0-RC.1`) is a pre-revenue clean-room IP asset (`$0 ARR`), and establish Stage-2 non-confidential demo boundaries. |
| **3:00 – 8:00** | **2. Understand Buyer Objectives** | Ask discovery questions first (never pitch blind): learn whether their priority is `BrandDNA` governance, `SceneGraph` design/reflow, CSV batch scaling, or white-label studio ownership. |
| **8:00 – 11:00** | **3. Creator Engine Positioning** | Frame concisely as **Brand-Governed Creative Automation Infrastructure** (`24.5K` LOC Python/TS monorepo) saving 4–6 months of R&D vs credit-locked APIs. |
| **11:00 – 14:00** | **4. Relevant Technology Brief** | Highlight 1:1 Python/TypeScript `SceneGraph` parity, `QualityGate` (`QG-01..06` auto-fixes), 7-step `WorkflowDAG`, and provider-agnostic AI (`deterministic`/`Ollama`/`BYOK`/`Gemini`). |
| **14:00 – 19:00** | **5. Live Verified Demo (`Sandbox`)** | Screen-share `Aurora Cloud Labs` live: trigger WCAG/lexical `QualityGate` catch + `Auto-Fix QG`, 4-ratio reflow, CSV batch export, and WAV waveform / WebM muxing (`0` slides). |
| **19:00 – 22:00** | **6. Integration Architecture Fit** | Explore `Option A/C` (full clean-room white-label deploy) vs `Option B` (core `BrandDNA`/`SceneGraph`/`DAG` SDK & engine embed) into buyer's existing DAM/MarTech stack. |
| **22:00 – 24:00** | **7. Evaluation Process & Timing** | Identify security/legal reviewers (`CB-01..CB-05` transparent checklist readiness), technical evaluators, and realistic 30–60 day diligence cadence. |
| **24:00 – 25:00** | **8. Clear Next Step** | Agree on concrete follow-up: send Stage-2 Architecture/Test Summary PDF or initiate Mutual NDA (`DUE_DILIGENCE_CHECKLIST.md`) for Stage-3 evaluation. |

---

## 2. Targeted Technical & Commercial Discovery Questions
- *Technical:* "Does your existing creative pipeline store assets centrally in PostgreSQL/S3 and need headless REST rendering (`Option B`), or do end-users need an embeddable React design + campaign studio (`Option A/C`)?"
- *AI & Privacy:* "Do enterprise compliance rules inside your customer base require local/private LLM (`Ollama` / `deterministic`) modes or BYOK endpoints?"
- *Media Licensing:* "Are royalty-free WebM VP9/Opus and SVG/PNG/PDF exports sufficient by default, or do you maintain an enterprise H.264/FFmpeg runtime (`FFMPEG_PATH`)?"
- *M&A Process:* "Who sponsors technical build-vs-buy evaluations on your team, and what deliverables (SBOM, clean-install walkthrough, IP schedule) does your legal team review under NDA first?"
