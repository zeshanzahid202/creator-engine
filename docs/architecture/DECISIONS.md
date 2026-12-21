# Architecture Decision Records (ADRs)

## ADR-001: Canonical Backend & Persistence Stack
- **Context:** The repository uses FastAPI + SQLAlchemy (async) + SQLite/Alembic (`apps/api`, `database/alembic`). Legacy references to Supabase remained in `apps/dashboard`.
- **Alternatives:** Migrate to Supabase/PostgreSQL-only or split microservices.
- **Decision:** Preserve FastAPI + SQLAlchemy + SQLite/Alembic as the single authoritative backend and persistence layer.
- **Consequences:** Zero-cost local-first execution, deterministic isolated test databases, and single-command migrations.
- **Rollback:** Reversible via git; Alembic maintains forward/backward schema history.

## ADR-002: Authoritative Font Engine Delegation
- **Context:** Both `engines/media/font_library.py` and `engines/media/typevault.py` exist.
- **Alternatives:** Merge into one file or maintain two independent catalogs.
- **Decision:** Keep `engines/media/font_library.py` as the canonical Google Fonts catalog/download engine and `engines/media/typevault.py` as its store-scoped facade (`TYPEVAULT_STORE_DIR`), as already wired in `apps/api/app/api/v1/endpoints/fonts.py`.
- **Consequences:** Single source of truth for 65 font families and license notices without breaking existing tests.
- **Rollback:** Reversible via git.

## ADR-003: FFmpeg Filtergraph Invocation & LGPL Redistribution Policy
- **Context:** Host FFmpeg `N-128227` (2026 build) removed `-filter_complex_script` and is compiled with `--enable-gpl --enable-version3`.
- **Alternatives:** Downgrade host FFmpeg or bundle GPL binary.
- **Decision:** Use inline `-filter_complex` (< 4096 chars) and `-/filter_complex` (>= 4096 chars) in `video_composer.py`, default exports to royalty-free `libvpx-vp9` + `libopus`, and exclude FFmpeg from the desktop installer until an audited LGPL build is supplied.
- **Consequences:** Multi-clip composition works on modern FFmpeg without shell injection, and the desktop installer avoids GPL binary redistribution.
- **Rollback:** Reversible via git (`4e9c4bf`).

## ADR-004: Versioned Module Manifest & Asset Handoff Contract
- **Context:** The 16 numbered studios and Project Launcher need a single machine-readable registry for independent entry, deep-link routing, permissions, and cross-module asset handoff.
- **Alternatives:** Hard-code tab lists separately in UI, API, and SDK.
- **Decision:** Define `CREATOR_MODULE_MANIFEST` (`MODULE_MANIFEST_VERSION = "1.0.0"`) in both `engines/shared_contracts/__init__.py` and `packages/shared-contracts/src/index.ts`, exposed via `GET /api/v1/modules/manifest` and `client.getModuleManifest()`.
- **Consequences:** UI, API, SDK, and future CLI/plugins share one authoritative capability & permission contract.
- **Rollback:** Additive; reversible via git.

## ADR-005: Durable Job Lifecycle, Idempotent Retry & Storage Checksums
- **Context:** Long-running media/export jobs need consistent cancel, retry, crash recovery, and file integrity verification without duplicating database tables.
- **Alternatives:** Introduce a separate job queue database or ad-hoc per-endpoint retry handlers.
- **Decision:** Reuse `processing_jobs` and `job_attempts` tables, adding `POST /api/v1/jobs/{job_id}/retry` (idempotent when active, capped at 5 attempts, RBAC-enforced), `POST /api/v1/jobs/recover-stale`, and `compute_file_sha256()` in `storage_security.py`.
- **Consequences:** Crash recovery and bounded retries work across SQLite/PostgreSQL with full auditability.
- **Rollback:** Additive; reversible via git.

## ADR-006: Legacy Dashboard Route Migration & Single-Shell Consolidation
- **Context:** `apps/dashboard` retains legacy routes (`/projects`, `/media`, `/editor`, `/clipping`, `/writing`, `/publishing`) while `apps/studio` is the authoritative ATELIER web and desktop workspace.
- **Alternatives:** Maintain two separate studio shells with duplicated state.
- **Decision:** Keep `apps/studio` (`#/studio/<module_id>`) as the single authoritative shell; map legacy dashboard routes 1:1 to `#/studio/overview`, `#/studio/assets`, `#/studio/video`, `#/studio/clipping`, `#/studio/writing`, and `#/studio/publishing` via `CREATOR_MODULE_MANIFEST` without duplicating backend or UI bundles.
- **Consequences:** Deep-link bookmarks and reload state restoration work uniformly across web and Electron desktop.
- **Rollback:** Reversible via git.
