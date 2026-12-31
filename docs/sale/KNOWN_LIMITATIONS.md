# Creator Engine — Known Limitations (`KNOWN_LIMITATIONS.md`)

**Status:** Phase 4 — Honest disclosure for exclusive-buyout diligence  
**Base Commit:** `02600635f8e6eaddb7f855556a8cb54631381e74`

This document separates **VERIFIED** facts, **REPORTED-BUT-NOT-RECHECKED** items, and **UNKNOWN** risks. No partial module is described as complete.

---

## 1. Four Partial Studio Modules (Decision 4D — VERIFIED in `apps/studio/src/App.tsx` & `apps/website/src/data/productFacts.js`)

| Module | Route / Tab ID | Status | Verified Meaning of "Partial" |
| :--- | :--- | :--- | :--- |
| **04 · AI Video Studio** | `video-gen` | `PARTIAL` | Persistent job queue and consent gate exist; without configured external provider API keys or a running local ComfyUI instance, generation fails closed (`HTTP 503`). No bundled generative video model is shipped. |
| **12 · Publishing Studio** | `publishing` | `PARTIAL` | Offline calendar views (`QUEUE`/`DAY`/`WEEK`/`MONTH`), timezone handling, `.ICS` export, and checklists are implemented; live OAuth publishing to YouTube, Meta, LinkedIn, and TikTok is gated (`HTTP 503`) pending approved third-party app credentials. |
| **13 · Analytics Studio** | `analytics` | `PARTIAL` | Displays local SQLite operational counts and CSV/JSON exports only. External social platform OAuth insights/metrics are not connected. |
| **15 · Review & Collaboration** | `reviews` | `PARTIAL` | Uses hashed tokens, coordinate/timecode comment pins, stale-approval `409` guards, and RBAC over authenticated HTTP polling. Real-time WebSockets and multi-user CRDT live canvas cursors are **not** implemented. |

---

## 2. Other Known Product & Perimeter Limitations

- **Marketing Contact Form (`apps/website/src/pages/Contact.jsx`):** Local client-side React state only (`setSubmitted(true)`). It does **not** send an email or persist inquiries to a backend API yet.
- **Public Pricing / Checkout:** None. Creator Engine is an exclusive one-buyer buyout candidate; there are no active subscription tiers, payment processors, or self-serve SaaS billing flows.
- **Website Local Auth Page (`apps/website/src/pages/Login.jsx`):** Targets `http://127.0.0.1:8000/api/v1/auth/*` directly. Works only against a running localhost FastAPI server, not as a hosted public SaaS signup.
- **Unsigned Windows Desktop RC (`apps/desktop/`):** Internal RC (`v1.1.0-RC.3`). Not code-signed (SmartScreen warning expected), requires host Python 3.x and FFmpeg on `PATH`, and macOS/Linux installers are not built or verified.
- **Verified Count Corrections (vs. earlier website copy):**
  - Live OpenAPI schema (`http://127.0.0.1:8000/api/v1/openapi.json`): **225 operations** (`GET`/`POST`/`PUT`/`PATCH`/`DELETE`) across **205 paths** (website previously said `224`).
  - Endpoint files in `apps/api/app/api/v1/endpoints/`: **24 files** (+ `router.py` aggregator = 25; website previously said `23`).
  - SQLite tables after Alembic `0001`–`0005`: **43 tables** (**42** excluding `alembic_version`; website previously said `38`).

---

## 3. Handoff to Phase 5 (Security Hardening)

*Reported during Phase 4 — NOT fixed here (out of scope):*
1. **Default CORS allowlist** in `apps/api/app/config/settings.py:34` and `apps/api/.env.example:17` still includes `localhost:3001` / `127.0.0.1:3001` (and `:3003`). Restrict in Phase 5 after confirming no active dependency.
2. **Test fixture secret regex hit** in `tests/test_step28_hardening_gate.py:26,28` (confirmed fake `sk-testsecret...` string used to test `redact_secrets()`). Confirm no real secrets exist in history or untracked local files during Phase 5.
3. **Production deployment hardening:** Validate JWT `SECRET_KEY` enforcement, rate limiting, CSRF/CORS origin lockdown, and local-auth exposure for `/api/v1/auth/register`.
4. **Contact form backend wiring** or explicit external booking link before public hosting.

---

## 4. Handoff to Phase 6 (Packaging, Licensing & IP Transfer)

*Reported during Phase 4 — NOT fixed here (out of scope):*
1. **FFmpeg licensing:** Local dev reports `gpl_v3` posture; commercial redistribution requires an audited LGPLv2.1+ FFmpeg build (`docker/Dockerfile.lgpl-ffmpeg` is a draft only).
2. **`apps/brand-studio/` rights review:** Excluded from deal pending verification of `@hatch/space-sdk` (`file:./sdk`), Express/Drizzle/React 19 stack, and any unique capabilities (`DesignStudio.tsx`, `WritingStudio.tsx`, `scene.ts`, `zip.ts`).
3. **Parent-company identifiers:** Rename/transfer `@unierax/ui`, `@unierax/shared`, root package name `unierax-creator-engine`, and Electron `appId` (`com.unierax.creatorengine.desktop`) / `copyright` (`Copyright (c) 2026 UniEraX`).
4. **Code signing & cross-platform builds:** Windows EV/OV signing, macOS Developer ID + notarization, Linux AppImage.
5. **Font, icon, and stock-media licence audit:** Verify bundled assets inside `apps/studio` and `storage/`.
