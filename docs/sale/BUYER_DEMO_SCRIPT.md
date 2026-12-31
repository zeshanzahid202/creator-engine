# Creator Engine — 10-Minute Private Buyer Demo Script (`BUYER_DEMO_SCRIPT.md`)

**Status:** Phase 7 — Rehearsed Technical Preview Script  
**Canonical Surfaces:** Website (`http://127.0.0.1:3000`), Studio (`http://127.0.0.1:3002`), FastAPI (`http://127.0.0.1:8000`)  
**Excluded from Demo:** Legacy dashboard (`:3001`), `brand-studio`, UniEraX products.  
**Tone:** Simple English, calm, honest. Never hide partial modules or unsigned status.

---

## Pre-Demo Check (2 minutes before call)
- Run `npm run dev:full` (or `scripts/start-local.ps1` + Website preview) and verify `GET http://127.0.0.1:8000/api/v1/health` returns `200 OK`.
- Sign in using a locally provisioned operator account (`python scripts/create_operator.py --email demo@local.test --name "Demo Operator"`).
- Close personal browser tabs, notifications, and terminals containing private paths.

---

## Segment 1 · 0:00–1:00 — Problem & Positioning
- **Spoken line:** *"Creator Engine is a local-first creative automation studio built for teams that want brand-governed design, video, audio, and campaign workflows without mandatory cloud lock-in. This is an exclusive one-buyer buyout candidate — UniEraX and every other UniEraX product are completely excluded."*
- **Expected result:** Website Hero visible on `:3000` (Darkroom Editorial visual, `"Request a Private Demo"` CTA).
- **Do NOT claim:** Public SaaS launch, recurring revenue, existing customers, or included UniEraX brands.

## Segment 2 · 1:00–2:00 — Website & Product Perimeter
- **Clicks:** Scroll Hero → click `16 Modules` (`/features`) → click `Download` (`/download`) → show `"Request a Private Demo"` (`/contact`).
- **Spoken line:** *"Everything you see on the site reflects the verified perimeter: Website, Unified Studio, FastAPI backend, worker, SDKs, and Electron shell. We removed legacy dashboard links, excluded brand-studio pending legal verification, and every primary button routes to a private demo inquiry — no public pricing or checkout."*
- **Fallback:** Use static `audit_evidence/website-visual/` screenshots if `:3000` fails to respond.
- **Do NOT claim:** Active subscription checkout, automated email submission on the static contact form, or signed public installer.

## Segment 3 · 2:00–5:00 — Core Studio Workflow (Strongest Working Modules)
- **Clicks:** Open `http://127.0.0.1:3002` → **Project Launcher** → create a demo project → rename/duplicate → open **Design Studio** (Konva canvas) or **BrandDNA Studio** (WCAG check) → **Campaign Factory** (1:1 / 9:16 / 16:9 reflow) → export `.ceproj` bundle.
- **Spoken line:** *"Inside Studio — the sole canonical product — the Project Launcher handles full local project CRUD and portable `.ceproj` export/import. Modules like Design, Image, Video, Audio, Writing, Animation, BrandDNA, Campaign Factory, Asset Library, Clipping, Automation, and Providers & Vault run locally against SQLite with zero mandatory paid API keys."*
- **Fallback:** Open a pre-created fictional demo project and show exported `.ceproj` archive structure.
- **Do NOT claim:** Live AI Video generation without BYOK keys/ComfyUI, or live social OAuth publishing.

## Segment 4 · 5:00–7:00 — Automation, API & SDK Proof
- **Clicks:** Open `http://127.0.0.1:8000/docs` (Swagger UI) → expand `GET /api/v1/health` → Execute → optionally show **14. Automation Studio** DAG cycle validation or `POST /api/v1/workflows/validate-dag`.
- **Spoken line:** *"Under the hood is a FastAPI v1 backend with 225 live OpenAPI operations across 24 endpoint files, backed by 43 SQLite tables (42 app tables plus `alembic_version`), plus typed TypeScript and Python SDKs. Public self-registration is disabled by default — operators are provisioned locally — and CORS is locked to explicit included origins."*
- **Fallback:** Show `docs/sale/SECURITY_POSTURE.md` endpoint auth matrix (`191` authenticated + `34` explicitly classified public/read-only/validator ops).
- **Do NOT claim:** Cloud-hosted multi-tenant scale or Redis-backed distributed rate limiting.

## Segment 5 · 7:00–8:30 — Honest Status & Blockers
- **Clicks:** Return to `/features` or show `docs/sale/KNOWN_LIMITATIONS.md` + `docs/sale/LICENCE_AND_IP_INVENTORY.md`.
- **Spoken line:** *"We want zero surprises in diligence. Thirteen items — Launcher plus twelve modules — work end to end. Four modules are honestly marked PARTIAL: AI Video needs external keys or ComfyUI, Publishing works offline with `.ICS` export while live OAuth is gated, Analytics reports local SQLite metrics only, and Review & Collab uses polling instead of WebSockets. For closing, our dev machine uses GPLv3 FFmpeg so we do not bundle it — commercial packaging requires an LGPL build or host-supplied FFmpeg, and the desktop RC is unsigned."*
- **Do NOT claim:** Complete status on the four partials, commercial FFmpeg clearance, or code-signed installer.

## Segment 6 · 8:30–10:00 — Handover & Next Step
- **Clicks:** Show `docs/sale/HANDOVER_MANIFEST.md` and `docs/sale/TRANSFER_CHECKLIST.md`.
- **Spoken line:** *"For transfer, we recommend a clean archive snapshot containing only included source, docs, SBOMs, notices, and security/handover manifests — zero seller keys, zero private DBs, and excluded `brand-studio` completely omitted. Next step is your technical diligence and legal review of the SBOM and FFmpeg posture."*
- **Do NOT claim:** Final sale price, included UniEraX assets, or pre-approved support SLAs.
