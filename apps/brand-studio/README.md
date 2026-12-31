# Excluded Module: Brand Studio (`apps/brand-studio`)

> **STATUS: EXCLUDED FROM DEAL**  
> This module is **excluded from the Creator Engine exclusive buyout deal** pending verification of rights, dependencies, licences, and any unique capabilities.  
> - Do **NOT** delete this directory.  
> - Do **NOT** claim it in buyer-facing material, demos, or release packages.  
> - It is excluded from default dev, build, typecheck, and Electron packaging flows.

## Why Excluded
- Uses local `@hatch/space-sdk` (`file:./sdk`), Express 5, Drizzle ORM, React 19, Recharts, and Zod 4 in an isolated stack separate from the canonical FastAPI + SQLite + `apps/studio` architecture.
- Provenance, licence compatibility, and third-party rights require separate legal/technical review (Phase 6).

## Dependency Isolation (Verified)
- Zero imports from `apps/studio`, `apps/website`, `apps/api`, `apps/dashboard`, or `packages/*`.
- Excluded from `apps/desktop/package.json` `extraResources`, `scripts/build_release_rc.py`, and `scripts/assemble_acquisition_package.py`.

## Files Present (Unique Prototype Surface to Review Before Any Disposition)
- `client/src/`: `App.tsx`, `DesignStudio.tsx`, `Panels.tsx`, `WritingStudio.tsx`, `api.ts`, `scene.ts`, `theme.css`, `ui.tsx`, `zip.ts`
- `server/src/`: `actions.ts`, `schema.ts`, `server.ts`
- `sdk/`: `client.tsx`, `fields.ts`, `index.ts`, `package.json`
- `DATA-PLAN.md`, `drizzle/`, `icon.webp`

## Historical Access (Outside Default Flow)
```bash
npm run install:brand-studio:excluded
npm run dev:brand-studio:excluded
npm run build:brand-studio:excluded
```
