# Archived Legacy Dashboard (`apps/dashboard`)

> **STATUS: ARCHIVED — SOURCE-ONLY**  
> This legacy Phase 01 dashboard (`:3001`) is **archived source-only**.  
> - It is **NOT** buyer-facing.  
> - It is **NOT** part of the Creator Engine demo flow.  
> - It is **NOT** presented as an included product surface.  
> - **Canonical product:** [`apps/studio`](../studio) (`:3002`) is the sole canonical buyer-facing Creator Engine product.

All source code is intentionally preserved in git for historical reference. Do not delete this directory.

## Shared Dependency Note
- Imports `@unierax/ui` (classified `SHARED-DEPENDENCY` because `apps/website` also imports `ThemeToggle`, `Badge`, and `Button` from it).
- Imports `@unierax/shared` (not imported by `apps/studio` or `apps/website`).

## Historical Access (Outside Default Flow)
If you intentionally need to inspect this archived app locally:
```bash
npm run dev:dashboard:archive
npm run build:dashboard:archive
```
