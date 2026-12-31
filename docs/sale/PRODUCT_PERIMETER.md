# Creator Engine — Product Perimeter (`PRODUCT_PERIMETER.md`)

**Status:** Phase 4 — Product Perimeter for exclusive-buyout readiness  
**Base Commit:** `02600635f8e6eaddb7f855556a8cb54631381e74` (`feat/website-visual`)  
**Branch:** `chore/phase4-product-perimeter`  
**Transaction Posture:** Exclusive one-buyer buyout candidate.

---

## 1. Explicit Parent-Company Exclusion

> **UniEraX and every other UniEraX product are NEVER included in the Creator Engine deal.**  
> Creator Engine is scoped as an exclusive one-buyer buyout; after sale, Creator Engine leaves UniEraX permanently. References to UniEraX in legacy source identifiers, npm scopes (`@unierax/*`), Electron metadata (`com.unierax.creatorengine.desktop`), and historical reports are recorded for Phase 6 transfer/rebranding cleanup and do **not** grant rights to any UniEraX brand, domain, or separate product.

---

## 2. Locked Product Perimeter Decisions

| Decision | Status | Rule |
| :--- | :--- | :--- |
| **4A — Canonical Product** | LOCKED | **Studio (`apps/studio`, `:3002`)** is the canonical buyer-facing product. **Legacy dashboard (`apps/dashboard`, `:3001`)** is **archived source-only**: preserved in git, not buyer-facing, not part of the demo, and not presented as included product surface. |
| **4B — `brand-studio` Exclusion** | LOCKED | **`apps/brand-studio`** is **excluded from the deal** pending rights, dependency, licence, and unique-capability verification. Preserved in git; not deleted; not claimed in buyer-facing material. |
| **4C — Website CTA & Pricing** | LOCKED | Every primary website CTA is exactly: **`"Request a Private Demo"`**. No checkout, no public pricing claim, and no self-serve signup/SaaS promise. |
| **4D — Four Partial Modules** | LOCKED | Disclosed honestly without expansion: **AI Video (`video-gen`)**, **Publishing (`publishing`)**, **Analytics (`analytics`)**, and **Review & Collaboration (`reviews`)**. |
| **5 — UniEraX Exclusion** | LOCKED | UniEraX and all other UniEraX products are permanently excluded from this deal. |

---

## 3. Canonical Surfaces & Default Ports

| Surface | Path | Default Port | Classification | Buyer-Facing |
| :--- | :--- | :--- | :--- | :--- |
| **Marketing Website** | `apps/website/` | `:3000` | `INCLUDE` | Yes |
| **Unified Studio** | `apps/studio/` | `:3002` | `INCLUDE` | Yes (Canonical Product) |
| **FastAPI Backend** | `apps/api/` | `:8000` | `INCLUDE` | Yes (Required API) |
| **Background Worker** | `apps/worker/` | Embedded / CLI | `INCLUDE` | No (Required Runtime) |
| **Electron Desktop Shell** | `apps/desktop/` | Desktop app | `INCLUDE` (unsigned RC) | Yes (Phase 6 signing pending) |
| **Legacy Dashboard** | `apps/dashboard/` | `:3001` (not started) | `ARCHIVE-SOURCE-ONLY` | No |
| **Brand Studio (Hatch)** | `apps/brand-studio/` | `:4173` (not started) | `EXCLUDE-FROM-DEAL` | No |

---

## 4. Default Dev / Demo / Build Commands

After Phase 4 cleanup, the default root scripts operate on the **included perimeter only** (Website + Studio + API):

```bash
# Default dev: Website (:3000) + Studio (:3002)
npm run dev

# Default dev with FastAPI backend (:8000 + :3002 + :3000)
npm run dev:full

# Studio + API only (canonical product demo)
npm run dev:studio:full

# Default build: Website + Studio only
npm run build

# Default typecheck: Studio + clean-room TypeScript packages
npm run typecheck

# Localhost startup scripts (Studio + API, no :3001)
powershell -ExecutionPolicy Bypass -File scripts/start-local.ps1
bash scripts/start-local.sh
```

Archived / excluded commands are explicitly labelled and kept **outside** the default flow:
- `npm run dev:dashboard:archive` / `npm run build:dashboard:archive` (`ARCHIVE-SOURCE-ONLY`)
- `npm run dev:brand-studio:excluded` / `npm run build:brand-studio:excluded` / `npm run install:brand-studio:excluded` (`EXCLUDE-FROM-DEAL`)

---

## 5. Summary of Classifications

See [`INCLUDED_EXCLUDED_MANIFEST.md`](INCLUDED_EXCLUDED_MANIFEST.md) for the complete path-by-path manifest.

- **INCLUDE:** Primary product surfaces (`apps/website`, `apps/studio`, `apps/api`, `apps/worker`, `apps/desktop`), clean-room packages (`packages/shared-contracts`, `packages/scene-engine`, `packages/brand-engine`, `packages/sdk`, `packages/python-sdk`), `engines/*`, `database/*`, core scripts, and sale docs.
- **ARCHIVE-SOURCE-ONLY:** `apps/dashboard/`, `packages/shared/` (imported only by archived `apps/dashboard`).
- **EXCLUDE-FROM-DEAL:** `apps/brand-studio/` (Hatch-origin module using `@hatch/space-sdk`), `_backups/`, `_quarantine/`, `research/repositories/`, local `storage/*.db*`, `.env*`.
- **SHARED-DEPENDENCY:** `packages/ui/` (imported by both `apps/website` [included] and `apps/dashboard` [archived]).
- **UNKNOWN-FOUNDER-DECISION:** Legacy `@unierax/*` npm scope & `com.unierax.creatorengine.desktop` identifier transfer/rebranding, `apps/brand-studio` long-term disposition after legal verification, and `apps/website/src/pages/Login.jsx` local-auth page role on the marketing site.

---

## 6. Verification Posture

- **VERIFIED:** Studio (`apps/studio`) has zero imports from `apps/dashboard`, `apps/brand-studio`, `@unierax/ui`, `@unierax/shared`, or `@hatch/*`.
- **VERIFIED:** `apps/desktop/package.json` `extraResources` bundles only `../studio/dist`, `../api`, `../worker`, `../../engines`, and `../../database` — neither `apps/dashboard` nor `apps/brand-studio` is packaged.
- **VERIFIED:** Live FastAPI OpenAPI schema reports **225 operations** (`GET`/`POST`/`PUT`/`PATCH`/`DELETE`) across **205 paths**, **24 endpoint files** in `apps/api/app/api/v1/endpoints/` (+ `router.py` = 25 files), and **43 SQLite tables** (42 excluding `alembic_version`) after Alembic `0001`–`0005`.
- **REPORTED-BUT-NOT-RECHECKED:** Full historical `STEP_01`–`STEP_30` test pass counts and hardware-specific render benchmarks from prior reports.
- **UNKNOWN:** Final legal opinion on `apps/brand-studio` (`@hatch/space-sdk`) rights, bundled font/media redistribution, and LGPL FFmpeg commercial build (handed to Phase 6).
