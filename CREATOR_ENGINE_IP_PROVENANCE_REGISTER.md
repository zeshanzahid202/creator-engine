# CREATOR ENGINE — IP PROVENANCE REGISTER (DAY 1)

**Date:** December 7, 2026  
**Baseline Git Commit:** `aa68e0023763d6d4e1c83925a7d18096e138cd2e` *(Note: Does NOT establish historical authorship or clean-room provenance.)*

---

## 1. Provenance & Ownership Classification

| Component / Path | Origin Classification | Known Ownership Facts | Unknown / Unverified Risks | Required Action Before Transfer |
| :--- | :--- | :--- | :--- | :--- |
| **`apps/api/`, `apps/worker/`, `apps/dashboard/`, `apps/website/`, `engines/`, `packages/`, `database/`, `scripts/`, `tests/`** | Founder-developed / AI-assisted local workspace code | Developed under UniEraX Creator Engine project; no `.git` history existed prior to `aa68e00`. | No signed contributor/founder IP assignment deed yet; no historical commit log. | Archive founder IP assignment + guardian/entity sign-off docs if legally required. |
| **`apps/brand-studio/`** (`client/`, `server/`, `drizzle/`, `DATA-PLAN.md`, `icon.webp`) | **Hatch-Origin Recovered Export** (`FEATURE_INVENTORY.md:12`, `DATA-PLAN.md:4,8`) | Generated from founder blueprint (`UniEraX_Three_Product_Master_Build_Blueprint.pdf`) on Hatch platform. | Hatch platform Terms of Service / commercial transferability archive not yet attached to repo. | Archive Hatch ToS IP ownership confirmation; strip Hatch branding/artifacts after risk review. |
| **`apps/brand-studio/sdk/` (`@hatch/space-sdk` shim)** | **Local Replacement Shim** (`KNOWN_ISSUES.md:4`) | Written locally using Node `node:sqlite`, `drizzle-orm/sqlite-proxy`, React Query, Zod; retains `__brand: "@hatch/space-sdk/action/v1"` (`sdk/index.ts:25,46`). | Carries `@hatch/*` package namespace & missing `LICENSE` header; dangling NTFS junction in `node_modules/@hatch/space-sdk`. | Rename to `@creator-engine/runtime-sdk` (or absorb into FastAPI) only after Hatch risk sign-off. |
| **UniEraX Parent Coupling** | Internal Branding / Personal Strings | Hardcoded `"UniEraX"`, `"unierax-creator-engine"` JWT issuer, `"creator@unierax.io"`, `"Muhammad Zeshan"`, `"Zeshan Zahid"`, `review.unierax.io`. | Acquirer cannot ship parent-company branding or personal founder credentials. | Decouple via white-label `config/brand.json` in Week 2. |
| **External Hotlinked Assets (`images.unsplash.com`)** | Third-Party External URLs | Hardcoded in `apps/api/app/api/v1/endpoints/projects.py:112` and 6 Dashboard pages. | External hotlinking leaks user IPs and creates unclear commercial bundling rights. | Purge all external Unsplash URLs; replace with local procedural SVG/Canvas artwork. |
| **`licenses/ATTRIBUTION.md`** | Outdated / Inaccurate Notice File | Lists 8 libraries (`ClipsAI`, `Faster-Whisper`, `PySceneDetect`, `MediaPipe`, `WaveSurfer.js`, `Lucide`, `Motion`, `Fabric.js`). | Lists 4 libraries **not installed/used** (`MediaPipe`, `WaveSurfer.js`, `Motion`, `Fabric.js`) and omits `FFmpeg`, `Recharts`, `Zustand`, `FastAPI`, `SQLAlchemy`, `Drizzle`, `Express`, `JSZip`, `OpenCV`. | Replace with verified `THIRD_PARTY_NOTICES.md` + CycloneDX SBOM. |

---

## 2. Explicit Hatch-Origin Component Inventory

All files in `apps/brand-studio/` directly derived from or coupled to the Hatch export:
- `apps/brand-studio/package.json` (`"@hatch/space-sdk": "file:./sdk"`) & `package-lock.json`
- `apps/brand-studio/sdk/{package.json,index.ts,client.tsx,fields.ts}` (local replacement shim retaining `@hatch/space-sdk` identifiers)
- `apps/brand-studio/node_modules/@hatch/space-sdk` (broken Windows NTFS junction pointing to `...\Desktop\UniEraX\03-UniEraX-Creator-Engine\apps\brand-studio\sdk`)
- `apps/brand-studio/client/src/{main.tsx,api.ts,App.tsx,Panels.tsx,scene.ts}` (direct imports from `@hatch/space-sdk/client` and `@hatch/space-sdk/fields`, plus `<SafeAreaTopScrim />`)
- `apps/brand-studio/server/src/actions.ts` (`import { defineAction, z, ... } from "@hatch/space-sdk"`)
- `apps/brand-studio/DATA-PLAN.md` (documents Hatch action runtime constraints and `ctx.blobs`/`ctx.inference`)

---

## 3. Original Code vs. Third-Party Code Boundary

- **Original Project Code (Subject to IP Transfer):** `174` source files (`23,369 LOC`) in `apps/`, `engines/`, `packages/`, `database/`, `scripts/`, `tests/` (excluding `apps/brand-studio/` items pending Hatch ToS verification, and excluding external `node_modules/` / Python `site-packages/`).
- **Third-Party Components:** Installed strictly via `package-lock.json` (250 + 346 npm packages), Python `site-packages` (58 distributions), Google Fonts (`Plus Jakarta Sans`, `Space Grotesk`, `Inter`, `JetBrains Mono`), and system `ffmpeg.exe` / `ffprobe.exe`.

---

## 4. Day 2 Verification & Isolation Updates (December 7, 2026)

- **Compatibility Adapter Verification (`apps/brand-studio/sdk/`):** Direct code audit of all 4 files (`package.json`, `index.ts`, `client.tsx`, `fields.ts` — 211 lines of TypeScript/TSX) confirms it is a **local compatibility adapter** implemented over `node:sqlite`, `drizzle-orm/sqlite-proxy`, `zod`, `@tanstack/react-query`, `react`, and `fetch`, preserving `__brand: "@hatch/space-sdk/action/v1"` for schema typing and `SafeAreaTopScrim` / `spaceQueryClient` / `actionFields` call signatures.
- **Portable Relative-Path Resolution:** Configured explicit relative `paths` in `apps/brand-studio/tsconfig.base.json`, `resolve.alias` in `apps/brand-studio/vite.config.ts`, and `tsx --tsconfig server/tsconfig.json` in `apps/brand-studio/package.json`. Verified by temporarily renaming `apps/brand-studio/node_modules/@hatch/space-sdk` aside that `typecheck`, `vite build`, and `tsx` runtime all succeed (`exit 0`) without relying on machine-specific Windows NTFS junctions. *(Note: On Day 2 inspection, `node_modules/@hatch/space-sdk` junction CreationTime `12/7/2026 11:45:29 AM` already pointed to `03-UniEraX-Creator-Engine\apps\brand-studio\sdk`.)*
- **Acquisition Deliverable Boundary:** While `apps/brand-studio/` (`client/`, `server/`, `drizzle/`, `DATA-PLAN.md`) now compiles and runs cleanly, its commercial transfer rights remain unverified until Hatch Terms of Service / ownership proof is archived. Accordingly, `apps/brand-studio/` remains **isolated from the clean-room IP core** (`apps/api/app/`, `apps/worker/`, `engines/`, `packages/`, `database/`) during Week 1 recovery.
- **Obsolete Mock Endpoint Quarantine:** Quarantined 7 legacy Phase 01 API files to `_quarantine/phase01_api/`, including `apps/api/api/v1/endpoints/projects.py` which previously harbored hardcoded `images.unsplash.com` mock URLs in dead code.

---

## 5. Day 3 Provenance & Asset Hygiene Updates (December 7, 2026)

- **Unsplash URL Removal (`apps/api`):** Removed hardcoded `images.unsplash.com` thumbnail URL from `apps/api/app/api/v1/endpoints/projects.py` (`thumbnail_url=None`). *(Note: UI marketing/mock pages in `apps/dashboard` remain queued for unification/quarantine cleanup.)*
- **Brand Studio Isolation Boundary Maintained:** Even after Day 3 security remediation (HS256 Bearer auth, server-derived `ctx.actor`, removal of public `/blobs` static exposure), `apps/brand-studio/` remains **isolated from the clean-room IP deliverable** pending Hatch ToS verification or Week 2+ clean-room replacement.
