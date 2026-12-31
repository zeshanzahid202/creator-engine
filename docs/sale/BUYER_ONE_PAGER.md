# Creator Engine — Buyer One-Pager (`BUYER_ONE_PAGER.md`)

**Exclusive One-Buyer Buyout Candidate · Technical Preview Summary**  
*No invented metrics, clients, revenue, pricing, domains, or trademarks.*

---

## What It Is
Creator Engine is a **local-first creative automation studio** uniting a Project Launcher and 16 creative modules over a Python FastAPI backend, SQLite database, React/TypeScript frontend, typed SDKs, and an Electron Windows wrapper.

## Transaction Perimeter
- **Included:** Website (`:3000`), Unified Studio (`:3002`), FastAPI backend (`:8000`), background worker, Electron shell (`apps/desktop`, unsigned RC), clean-room TypeScript/Python packages & SDKs, 16 Python engines, Alembic migrations (`0001`–`0005`), scripts, tests, SBOMs, and sale documentation.
- **Archived (withheld by default):** Legacy dashboard (`apps/dashboard`, `:3001`), `packages/shared`.
- **Excluded (never included):** `apps/brand-studio/` (`@hatch/space-sdk`), `_backups/`, `_quarantine/`, `research/repositories/`, local `.env`/`.db` files, **UniEraX and every other UniEraX product**.

## Verified Engineering Metrics
- **Modules:** Project Launcher + 16 Studio modules (`13` working · `4` partial · `0` broken)
- **Backend API:** `225` live OpenAPI operations across `205` paths (`24` endpoint files; `191` authenticated + `34` explicitly classified public/auth/read-only/validator ops)
- **Database:** `43` SQLite tables (`42` app tables + `alembic_version`)
- **Security baseline (Phase 5):** Argon2id password hashing, HS256 JWT with revocation table & fail-closed secret validation, public self-registration disabled by default (`ALLOW_PUBLIC_REGISTRATION=false`), explicit CORS allowlist (`:3000`, `:3002`), API CSP & security headers, `0` npm audit vulnerabilities (`299` deps).

## Strongest Working Modules
Design Studio (Konva + SceneGraph v1.0), Image Studio, Video Studio (local FFmpeg timeline), Audio Studio (WaveSurfer + local SAPI5 TTS), Writing Studio (Markdown/DOCX/PDF + LTR/RTL), Animation Studio, BrandDNA Studio (WCAG checks), Campaign Factory (1:1 / 9:16 / 16:9 reflow + provenance ZIP), Asset Library, Clipping Studio, Automation Studio (DAG + CSV batch), and Providers & Vault (Fernet BYOK encryption).

## Honest Partial Modules (Not Expanded)
1. **04 · AI Video Studio** — Requires configured external provider API keys or local ComfyUI; fails closed (`503`) otherwise.
2. **12 · Publishing Studio** — Offline calendar & `.ICS` export work; live OAuth publishing gated (`503`).
3. **13 · Analytics Studio** — Local SQLite operational metrics & CSV/JSON export only; no external social insights.
4. **15 · Review & Collaboration** — Token/pin/409-guard approvals via HTTP polling (no WebSockets or CRDT).

## Packaging, Licensing & Closing Notes
- **FFmpeg:** Dev workstation binary is **GPLv3** — **not bundled**. Buyer must use host-supplied FFmpeg or build an audited LGPLv2.1+ binary (`docker/Dockerfile.lgpl-ffmpeg` reference).
- **Desktop RC:** Unsigned internal Windows RC (`v1.1.0-RC.3`, predates Phases 3–6); requires host Python & FFmpeg. Buyer signs post-transfer with own certificate.
- **Legal review:** Recommended for native Python wheels (`ctranslate2`, `opencv-python`), FFmpeg LGPL posture, and IP assignment agreement.

## Next Step
Request a private technical walkthrough and diligence package review. Pricing, support/transition terms, and final brand/`appId` transfer are negotiated directly with the founder.
