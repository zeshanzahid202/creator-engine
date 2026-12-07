# CREATOR ENGINE — BRAND STUDIO RECOVERY REPORT (DAY 2)

**Date:** December 7, 2026  
**Branch:** `dev/acquisition-mvp` (based on `aa68e0023763d6d4e1c83925a7d18096e138cd2e`)  
**Workspace Component:** `apps/brand-studio/`  
**Commercial Status:** **Recovered for Local Verification — Isolated Pending Hatch ToS Archive**

---

## 1. Root Cause & Junction Forensics

1. **Day 1 Baseline Failure (`10:46 AM`):** During Day 1 baseline verification, `apps/brand-studio/node_modules/@hatch/space-sdk` was a dangling Windows NTFS directory junction pointing to the pre-rename directory (`...\Desktop\UniEraX\03-UniEraX-Creator-Engine\apps\brand-studio\sdk`), causing `tsc`, `vite build`, and `tsx server/src/server.ts` to fail with `TS2307` and `ERR_MODULE_NOT_FOUND`.
2. **Day 2 Initial Observation:** On Day 2 startup inspection, the NTFS junction (`CreationTime: 12/7/2026 11:45:29 AM`) had been updated to point to the active workspace path (`C:\Users\muhmmad zeshan zahid\OneDrive\Desktop\03-UniEraX-Creator-Engine\apps\brand-studio\sdk`).
3. **Structural Portability Risk:** Relying on a Windows NTFS junction inside gitignored `node_modules/` with a machine-specific absolute path guarantees breakage on any folder move, fresh Git clone without online `npm install`, or cross-OS transfer.

---

## 2. Hatch SDK Ownership & Provenance Classification

Direct code inspection of `apps/brand-studio/sdk/` (4 files, 211 lines) established the following separation:

| Layer | Files | Classification | Provenance Facts & Acquisition Boundary |
| :--- | :--- | :--- | :--- |
| **SDK Runtime Shim** | `apps/brand-studio/sdk/{package.json,index.ts,client.tsx,fields.ts}` | **Local Compatibility Adapter** | Implemented using Node built-in `node:sqlite`, `drizzle-orm/sqlite-proxy`, `zod`, `@tanstack/react-query`, `react`, and standard `fetch`. Retains `__brand: "@hatch/space-sdk/action/v1"` (`sdk/index.ts:25,46`) solely for API contract parity. |
| **Brand Studio Application** | `apps/brand-studio/{client/,server/,drizzle/,DATA-PLAN.md,app.db}` | **Hatch-Origin Export / Adapted App** | Uses `@hatch/space-sdk` imports, `.hatch-space-root[data-hatch-space-root]`, and Hatch runtime conventions. Commercial transferability remains unverified until Hatch Terms of Service / ownership rights are archived. Isolated from clean-room Creator Engine core (`apps/api/app/`, `apps/worker/`, `engines/`). |

---

## 3. Reproducible Portable Recovery Applied

Zero external dependencies were installed (PKR 0, offline). SDK resolution no longer depends on any NTFS junction:

1. **`apps/brand-studio/tsconfig.base.json`:** Added `"baseUrl": "."` and explicit relative `"paths"` mapping `@hatch/space-sdk`, `@hatch/space-sdk/client`, and `@hatch/space-sdk/fields` to `./sdk/index.ts`, `./sdk/client.tsx`, and `./sdk/fields.ts`.
2. **`apps/brand-studio/vite.config.ts`:** Added `resolve.alias` pointing `@hatch/space-sdk/client`, `@hatch/space-sdk/fields`, and `@hatch/space-sdk` directly to `path.resolve(__dirname, "sdk/...")`.
3. **`apps/brand-studio/package.json`:** Updated `dev:server` (`tsx --tsconfig server/tsconfig.json watch server/src/server.ts`) and `start` (`tsx --tsconfig server/tsconfig.json server/src/server.ts`) so Node/TSX resolves `paths` directly without needing `node_modules/@hatch/space-sdk`.
4. **`apps/brand-studio/client/src/DesignStudio.tsx`:** Replaced redundant dynamic `import("./scene")` inside template click handling with static import of `resolveTokens` from `./scene`, eliminating Vite's mixed dynamic/static module warning.
5. **`apps/brand-studio/server/src/server.ts`:** Added `const host = process.env.HOST || "127.0.0.1";` to `app.listen(port, host, ...)` so Brand Studio binds strictly to loopback by default.
6. **Junction-Less Verification:** Verified by temporarily renaming `apps/brand-studio/node_modules/@hatch/space-sdk` aside: `npm --prefix apps/brand-studio run typecheck` (`RC=0`), `npm --prefix apps/brand-studio run build` (`RC=0`), and `tsx --tsconfig apps/brand-studio/server/tsconfig.json apps/brand-studio/server/src/actions.ts` (`RC=0`) all succeeded cleanly.

---

## 4. Isolated End-to-End Workflow Verification

Executed against an isolated copy of `apps/brand-studio/app.db` and temporary blob directory (`127.0.0.1:4013`) via both Python API verification and live Chromium WebView UI interaction. Original `apps/brand-studio/app.db` SHA-256 remained unchanged (`99fa2d4577c6ecfebdaa7f76df1b42f464bc61fc8e60968941af00668eb92b5d`).

| # | Workflow | Status | Scope & Observed Evidence |
| :-: | :--- | :---: | :--- |
| 1 | **Brand Creation & Editing** | **VERIFIED WORKING** | Created `"Day2 Brand Kit"` via UI/actions (`createBrandKit` + `updateBrandKit`). |
| 2 | **Brand Kit Persistence** | **VERIFIED WORKING** | Immutable versioning `v1 -> v2` persisted in SQLite (`listBrandKits` + Browser Brand Kits History UI). |
| 3 | **Campaign Creation** | **VERIFIED WORKING** | Created `"Day2 Recovery Launch"` bound to `v2` brand version (`createCampaign`, Instagram + Blog channels). |
| 4 | **Template Plan Generation** | **VERIFIED WORKING (Rule-Based)** | `generatePlan` produced 6 deliverables (`engine: "rule-based"` — explicitly not generative AI). |
| 5 | **Design Studio** | **VERIFIED WORKING** | Loaded scene JSON, edited text/font/background, saved immutable `v2` revision (`saveRevision`, `validateRevision`). |
| 6 | **Writing Studio** | **VERIFIED WORKING (Rule-Based)** | `rewriteText` (`formal` / `Make punchier`, `engine: "rule-based"`) updated copy and persisted `v2` revision. |
| 7 | **Asset Library** | **VERIFIED WORKING** | Uploaded 64x64 PNG logo (`uploadAsset`), served via `/blobs/...` HTTP 200, listed cleanly via `listAssets`. |
| 8 | **Review & Approval Workflow** | **VERIFIED WORKING** | `submitReview`, `getReviewByToken`, `addReviewComment`, and `decideReview` (`approved`) bound immutable `contentHash`. |
| 9 | **PNG Rendering** | **VERIFIED WORKING** | API verified IHDR + SHA-256 (`job-1.png`: `1080x1080`, `38,330 bytes`); Live Browser HTML5 Canvas `renderScenePng` produced `job-2.png` (`1080x1350`, `124,088 bytes`, PNG magic header `\x89PNG\r\n\x1a\n` verified on disk). |
| 10 | **ZIP Export** | **VERIFIED WORKING** | `buildExport` + client-side `JSZip` (`Build & download ZIP pack`) completed `Export #2` (`day2-recovery-launch-pack.zip`, `41,236 bytes`) containing rendered PNG, markdown copy, `captions.csv`, `calendar.csv`, and `manifest.json`. |
