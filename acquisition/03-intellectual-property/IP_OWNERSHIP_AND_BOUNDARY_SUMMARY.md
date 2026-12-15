# IP Ownership & Clean-Room Boundary Summary

Full component register: [`docs/INTELLECTUAL_PROPERTY_REGISTER.md`](../../docs/INTELLECTUAL_PROPERTY_REGISTER.md).

## Ownership Boundary Summary
- **Included Clean-Room Proprietary Scope (`305` tracked RC files in `creator-engine-v1.0.0-RC.1.zip`):** `apps/studio/`, `apps/api/`, `apps/worker/`, `packages/{shared-contracts,scene-engine,brand-engine,sdk}/`, `engines/`, `database/`, `tests/`, `scripts/`, `docs/`.
- **Strict Quarantine Exclusion (`0` cross-references verified via `git grep -i "@hatch"`):** `apps/brand-studio/` (and `apps/brand-studio/node_modules/@hatch/space-sdk`, `apps/brand-studio/app.db*`) is strictly excluded from `SBOM_RELEASE_RC1.cdx.json` and `dist_rc/creator-engine-v1.0.0-RC.1.zip`.
- **UniEraX Parent Separation:** Product white-label strings live cleanly in `@creator-engine/shared-contracts` (`DEFAULT_WHITE_LABEL_CONFIG`), with zero runtime dependency on other UniEraX products.
- **Required Legal Action Before Closing:** Execute signed founder IP assignment deeds (baseline git commit began at `aa68e00`) and resolve commercial media runtime notices (`docs/COMMERCIAL_BLOCKERS.md`).
