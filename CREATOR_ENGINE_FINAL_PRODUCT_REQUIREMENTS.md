# CREATOR ENGINE — FINAL PRODUCT REQUIREMENTS DOCUMENT (PRD)

**Document Version:** 1.0 (Post-Audit Strategic Baseline)  
**Date:** December 7, 2026  
**Status:** Planning Only — Pending Founder Approval  
**Grounded In:** [CREATOR_ENGINE_MASTER_AUDIT_REPORT.md](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_MASTER_AUDIT_REPORT.md)  
**Budget Constraint:** Strictly **PKR 0** additional cash expenditure

---

## 1. Strategic Product Positioning & Commercial Objective

### 1.1 Purpose of the Product
Creator Engine is being refactored and built as an **independently transferable, white-label, Brand-Governed Creative Automation Infrastructure** intended for **exclusive strategic acquisition** (Model A) by an international mid-market software company (e.g., DAM, brand management, social scheduling, CRM/martech, or creative automation vendors such as Marq, Papirfly, MediaValet, Canto, Later, Metricool, Brevo, Creatopy/The Brief, Cloudinary, or TechSmith).

### 1.2 Core Pivot From the Audit
The audit established that the current repository is **two disconnected silos** (`Video & AI Studio OS` + `Brand Studio`) with only **16% verified end-to-end functional completeness**, **10 static mock studio pages**, critical security bypasses, no `.git` history, and a non-starting Brand Studio (`@hatch/space-sdk` broken NTFS junction). Attempting to rebuild Canva, Adobe Creative Cloud, and CapCut across 14 studios at PKR 0 is impossible and destroys buyer credibility.

**Final Product Definition:**  
**Creator Engine** is a unified, self-hostable **Brand-Governed Creative Automation Engine, Headless Rendering API, and Embeddable Studio** that turns **one Brand DNA profile + one Campaign Brief (+ optional Master Video)** into **editable, quality-gated, brand-consistent multi-format graphics, copy variants, and vertical video clips**—with zero mandatory cloud AI fees.

### 1.3 Strict Non-Transfer / Decoupling Boundary
Creator Engine must be **100% decoupled** from UniEraX:
- Zero hardcoded `"UniEraX"`, `"creator@unierax.io"`, `"Muhammad Zeshan"`, `"Zeshan Zahid"`, `review.unierax.io`, or `@hatch/*` strings in source code, JWT claims, database seeds, or UI.
- All product identity, default palettes, and hostnames loaded from configuration (`config/brand.json` and environment variables).
- Standalone Git repository containing zero references to UniEraX's parent brand or six other products.

---

## 2. Target Buyer & User Personas

| Persona | Role in Acquisition / Usage | Primary Jobs-to-be-Done |
| :--- | :--- | :--- |
| **Acquiring Product / Engineering VP (Buyer)** | Evaluates technical due diligence, IP cleanliness, architecture, benchmarks | Embed a white-label creative factory + video reflow engine via REST/SDK/Docker in <1 day without hiring a 5-person FFmpeg/Canvas team for 6–12 months. |
| **Brand Director / Creative Ops Lead** | Configures Brand DNA & approves campaigns | Lock colors, typography, restricted words, logos, and safe zones; review exact SHA-256-bound revisions via expiring links. |
| **Campaign Designer / Video Editor** | Produces & refines multi-format assets | Edit Scene Graph layouts visually, run active-speaker 9:16 video reframing & kinetic captions, pass automated Quality Gate, batch render. |
| **Developer / Agent Integrator** | Integrates API / SDK / MCP | Trigger `Brief -> Plan -> Reflow -> Quality Gate -> Batch Render -> ZIP` programmatically from a CRM, DAM, PIM, or AI agent. |

---

## 3. Six Priority Core Technologies (Scope Centerpiece)

1. **Universal Creative Scene Graph (`SceneGraph v1.0`)**: Single portable JSON intermediate representation (IR) covering both 2D spatial graphics (`rect`, `ellipse`, `image`, `text`, `logo_slot`, constraints) and temporal video/caption tracks (`video_segment`, `crop_keyframes`, `caption_track`).
2. **Machine-Readable Brand DNA Engine (`BrandDNA v1.0`)**: Immutable, versioned brand specification enforcing palette tokens, typography hierarchy, restricted terms, voice/tone rules, logo clear-space, and channel safe zones.
3. **Intelligent Cross-Format Layout & Video Reflow Engine**:
   - Deterministic 2D constraint solver adapting a master creative across `1:1`, `4:5`, `9:16`, `16:9`, and `1.91:1` without overlap or clipping.
   - Real OpenCV/face-tracked + shot-boundary-aware 16:9 -> 9:16 video reframing (`engines/reframing/`) + FFmpeg word-level ASS caption burn-in (`engines/captions/`).
4. **Integrated One-Click Campaign Factory**: Single orchestrator producing editable graphic scenes, brand-governed copy scaffolds, and short-form video clips from one brief + optional source video, with headless batch rendering (Playwright + FFmpeg), retry recovery, and campaign ZIP export.
5. **Automated Creative Quality Gate (`QualityGate v1.0`)**: Blocking & advisory verification engine checking bounding-box collisions, safe-zone violations, WCAG 2.1 AA contrast, Brand DNA compliance, and output binary integrity (PNG IHDR + FFprobe stream verification + SHA-256 checksums).
6. **Headless Creative Automation SDK & APIs**: OpenAPI 3.1 REST API, TypeScript SDK (`@creator-engine/sdk`), embeddable `<SceneEditor />` React component, HMAC webhooks, and Model Context Protocol (MCP) server tools.

---

## 4. Preservation vs. Quarantine Matrix (Grounded in Existing Repo)

| Existing Component / File | Audit Status | Final Product Decision |
| :--- | :--- | :--- |
| `engines/rendering/{probe,metadata,validation,thumbnails,transcoding,trimming,exports,progress,utils}/` | Verified Working (7/7 tests) | **PRESERVE & HARDEN** (add path containment + LGPL FFmpeg `libopenh264` option). |
| `engines/audio_analysis/`, `engines/scene_analysis/`, `engines/clipping/` | Working DSP / Heuristic | **PRESERVE & REFACTOR** (keep PySceneDetect, FFmpeg silencedetect, boundary refiner, IoU deduplicator). |
| `engines/transcription/` | Broken fallback (`FallbackProvider`) | **PRESERVE `faster_whisper_provider.py` + `audio_extractor.py`; DELETE `FallbackProvider`** (fail explicitly; fix temp file race & `builtins.open` patch). |
| `engines/rendering/reframing/converter.py` | Static fit/crop only | **UPGRADE** with real OpenCV face/saliency tracking keyframes in `engines/reframing/`. |
| `apps/brand-studio/client/src/{scene.ts,DesignStudio.tsx,WritingStudio.tsx,Panels.tsx,zip.ts}` & `server/src/{schema.ts,actions.ts}` | Strong P0 logic, blocked by junction & missing auth | **RECOVER, EXTRACT & UNIFY** into the single Studio UI and Unified FastAPI backend. |
| `apps/api/app/{models,schemas,core,api/v1/endpoints}` & `apps/worker/` | Partial + Critical Security Bugs | **PRESERVE STRUCTURE & REMEDIATE** (fix auth, IDOR, `/notifications/`, `/usage/`, move worker out-of-process). |
| `apps/api/api/`, `apps/api/core/`, `apps/api/main.py` | Dead Phase 01 mock duplicates | **QUARANTINE / REMOVE** during cleanup phase. |
| `CaptionStudio.jsx`, `SmartReframeStudio.jsx`, `ColorGradingStudio.jsx`, `EnhancementLab.jsx`, `AIWritingStudio.jsx`, `ThumbnailStudio.jsx`, `ContentPlanner.jsx`, `MultiPublishing.jsx`, `AgencySuite.jsx`, `ManagementSuite.jsx` | 100% Static Mockups | **QUARANTINE / REMOVE FROM NAVIGATION** (do not ship fake screens to buyers). |
| `apps/website/` | Static marketing pages with fake forms & inflated claims | **REWRITE / ALIGN** as a concise **Technical Product & SDK Showcase** reflecting verified capabilities only (or keep minimal demo landing). |

---

## 5. Essential Functional Requirements (Acquisition MVP Scope)

### FR-1: Unified Identity, Authentication & Multi-Tenant RBAC
- **FR-1.1:** Single email/password registration & login with Argon2id/bcrypt password hashing and cryptographically verified HS256/RS256 JWTs (`verify_signature=True`, explicit `exp`/`sub`/`iss`).
- **FR-1.2:** Strict workspace RBAC (`owner`, `director`, `designer`, `copywriter`, `reviewer`, `viewer`) enforced server-side on **every** endpoint, blob download, SSE stream, and worker payload.
- **FR-1.3:** API Keys (`ce_live_*` SHA-256 hashed in DB) scoped to workspace + permissions for headless SDK/API integrations.

### FR-2: Brand DNA Engine
- **FR-2.1:** Create and append immutable `brand_versions` (`v1`, `v2`, ...) containing semantic palette (`primary`, `secondary`, `accent`, `surface`, `background`, `text_primary`, `text_inverse`), approved fonts, tone parameters, restricted words list, logo asset reference + clear-space rule, and default disclaimers.
- **FR-2.2:** Campaigns and Deliverables bind to a specific `brand_version_id` so historical approvals remain reproducible even when Brand DNA evolves.

### FR-3: Universal Scene Design Studio & Cross-Format Reflow
- **FR-3.1:** Interactive 2D canvas supporting `text`, `rect`, `ellipse`, `image`, `logo_slot` layers with pointer drag, **on-canvas resize & rotation handles**, layer alignment (center/edges), 50-step undo/redo, and keyboard shortcuts (`Delete`, `Ctrl/Cmd+Z`, `Ctrl/Cmd+Shift+Z`, arrow nudge).
- **FR-3.2:** One-click **Cross-Format Reflow** converting any master `SceneGraph v1.0` to `1080x1080`, `1080x1350`, `1080x1920`, `1920x1080`, and `1200x628` (`1.91:1`) via deterministic constraint solving—zero distorted text scaling (`sx != sy` bug eliminated).
- **FR-3.3:** Export single scenes to PNG (server IHDR-verified), JPEG, and SVG; support portable `.scene.json` import/export.

### FR-4: Video Intelligence, Active Reframe & Kinetic Captions
- **FR-4.1:** Video upload (500 MB cap, magic-byte validated), FFprobe metadata extraction, 720p faststart proxy, HTTP 206 Range streaming, accurate/fast trim, and MP4 export (`draft`/`standard`/`high` via LGPL-compatible encoder profile).
- **FR-4.2:** Real speech transcription via pre-cached `faster-whisper` (`tiny.en` INT8) with word timestamps—failing explicitly with actionable status when model/audio is unavailable (never returning fake transcript text).
- **FR-4.3:** Active-Subject Video Reframe (`16:9` -> `9:16` / `1:1` / `4:5`) combining `PySceneDetect` shot boundaries + OpenCV face detection + EMA camera smoothing + FFmpeg dynamic crop.
- **FR-4.4:** Word-level ASS subtitle generator burning Brand DNA-styled captions (`font`, `primary`/`accent` highlight color, `safe_zone` margin) directly into exported MP4 clips.

### FR-5: Integrated One-Click Campaign Factory
- **FR-5.1:** Accept `CampaignBrief` (`brand_kit_id`, `objective`, `offer`, `audience`, `channels[]`, `tone_override`, `cta`, `start_date`, optional `source_media_asset_id`).
- **FR-5.2:** Generate a deterministic multi-channel deliverable graph:
  - Graphic deliverables (`SceneGraph v1.0` instantiated per channel preset via Constraint Solver using Brand DNA tokens + typography + logo).
  - Copy deliverables (channel-length-constrained headline, caption, CTA, email/ad blocks respecting restricted words; optional local/BYOK LLM enhancement cleanly labeled `mode: "ai" | "deterministic"`).
  - Video deliverables (if `source_media_asset_id` supplied: top N highlight clips reframed to `9:16` with burned-in Brand DNA captions).
- **FR-5.3:** Headless **Batch Render Pipeline** (server-side Playwright Chromium for PNG + FFmpeg for MP4) with per-deliverable job tracking, partial failure isolation, and idempotent retry.
- **FR-5.4:** Export complete Campaign Package ZIP (`manifest.json` with SHA-256 provenance, `captions.csv` formula-sanitized, `calendar.csv`, rendered PNGs, and rendered MP4s).

### FR-6: Automated Creative Quality Gate & Provenance Approvals
- **FR-6.1:** Automated validation scoring (`0–100`, `pass | warn | fail`) blocking export/approval on critical failures (layer collision, text overflow, WCAG contrast <3:1, restricted word match, off-canvas safe-zone violation, broken asset, IHDR/FFprobe mismatch).
- **FR-6.2:** Immutable revision history (`content_hash` SHA-256) + expiring client review links (token hashed in DB) binding approval decisions to exact hashes.

### FR-7: Headless SDK, REST API & MCP Interface
- **FR-7.1:** OpenAPI 3.1 REST endpoints for Brand DNA CRUD, Brief->Campaign generation, Scene Reflow, Quality Gate check, Video Clip/Reframe, Headless Batch Render, Webhook delivery, and ZIP export.
- **FR-7.2:** Publishable TypeScript SDK (`@creator-engine/sdk`) + embeddable editor widget (`iframe`/`React` component) + MCP server tool definitions.

---

## 6. Essential Screens vs. Deferred Expansion

### Essential Acquisition Screens (8 Focused Views)
1. **Sign-In / Registration & Workspace Switcher** (real JWT auth, API key manager).
2. **Overview & Diagnostics** (real DB metrics, queue health, local/BYOK engine status).
3. **Brand DNA Studio** (versioned palettes, fonts, restricted terms, voice, logo clear-space, live contrast preview).
4. **Campaign Factory** (Brief form -> Deliverable matrix -> Batch Render progress -> ZIP Download).
5. **Scene Design Studio** (2D canvas with resize/rotate/align handles, Cross-Format Reflow preview strip, live Quality Gate panel).
6. **Video Clipping & Reframe Studio** (Upload -> Whisper Transcript -> Clip Candidates -> Active-Tracked 9:16 + Caption preview -> MP4 Export).
7. **Asset Library** (Unified authenticated image & video DAM with tags, folders, license metadata, previews).
8. **Client Approvals & Quality Audit** (Expiring token review portal + SHA-256 provenance badge).

### Explicitly Deferred Beyond 30-Day Acquisition MVP (P2/P3)
- Full multi-track NLE transitions/keyframes, standalone Audio Studio/voice cloning, generative diffusion image/video synthesis, live Meta/TikTok/YouTube OAuth auto-publishing, Stripe billing, real-time multiplayer CRDT, and Super Admin dashboards.

---

## 7. Non-Functional Requirements

- **Security:** Zero Critical/High OWASP vulnerabilities; authenticated blob/media access; strict path canonicalization; CSV formula escaping; rate limiting on auth and compute jobs.
- **Portability & Licensing:** 100% permissive or properly isolated dependencies; **LGPL FFmpeg (`libopenh264`)** compatibility; zero external stock hotlinks; single `docker-compose.yml` self-hosted boot.
- **Hardware Ceiling (PKR 0 Dev Environment):** Must operate reliably within **8 GB total RAM** (`MAX_CONCURRENT_JOBS=1` for Whisper/Video, `<=2` for Playwright/FFmpeg), with bounded timeouts and zero mandatory GPU or paid API calls.
- **Reliability:** Out-of-process worker with atomic job claiming, subprocess cancellation, and structured error reporting.
