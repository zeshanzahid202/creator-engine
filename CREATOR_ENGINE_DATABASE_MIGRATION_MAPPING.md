# CREATOR ENGINE — UNIFIED DATABASE MIGRATION MAPPING

**Date:** December 8, 2026  
**Scope:** Week 1, Day 4 — Legacy-to-Unified Schema Mapping & Isolated Alembic Baseline  
**Alembic Location:** [`database/alembic/`](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/database/alembic/alembic.ini)  
**Initial Revision:** `0001_unified_core_baseline`

---

## 1. Migration Safety Policy

1. **Zero Original Database Mutation:** Original SQLite databases (`storage/unierax.db`, `storage/temporary/audit_isolated_test.db`, `apps/brand-studio/app.db` + `-shm`/`-wal`) remain untouched.
2. **Alembic Default Isolation:** `database/alembic/alembic.ini` defaults `sqlalchemy.url` to a disposable sandbox path (`sqlite:///./storage/temporary/alembic_sandbox.db`), overridden dynamically via `ALEMBIC_DATABASE_URL` in CI/tests.
3. **Hatch Legacy Schema Isolation:** Tables defined inside `apps/brand-studio/server/src/schema.ts` and `apps/brand-studio/app.db` remain excluded from automated data import unless Hatch IP provenance is resolved or records are re-entered via clean-room APIs.

---

## 2. Legacy FastAPI Core Tables -> Unified Schema Baseline (`0001_unified_core_baseline`)

All **27** clean-room FastAPI SQLAlchemy models under `apps/api/app/models/` map directly into the baseline Alembic revision with UUID string primary keys and enforced foreign keys (`PRAGMA foreign_keys=ON` on SQLite):

| Domain | Tables in Baseline Revision (`0001`) | Ownership / Integrity Posture |
| :--- | :--- | :--- |
| **Identity & Auth** | `profiles`, `workspaces`, `workspace_members`, `workspace_invitations`, `user_preferences`, `revoked_tokens` | Clean-room; Argon2id `password_hash`, explicit member role `UniqueConstraint`, revoked JTI blacklist. |
| **Projects & Media** | `projects`, `project_settings`, `media_folders`, `media_assets` | Clean-room; tenant-scoped `workspace_id` FKs and storage path containment. |
| **AI & Worker Jobs** | `processing_jobs`, `job_attempts`, `transcripts`, `transcript_segments`, `detected_scenes`, `clip_candidates`, `clips` | Clean-room; word-level timestamps, PySceneDetect cut bounds, workspace isolation indexes. |
| **Timeline & Rendering** | `timelines`, `timeline_revisions`, `caption_tracks`, `caption_segments`, `render_jobs`, `exports` | Clean-room; JSON track/caption revisions (`SceneGraph v1.0` binding ready in Week 2). |
| **Brand, Usage & Audit** | `usage_events`, `brand_kits`, `notifications`, `audit_logs` | Clean-room; per-user notification isolation + workspace audit logging. |

---

## 3. Isolated Legacy Brand Studio Tables (`apps/brand-studio/app.db`) — Target Disposition

These Drizzle tables use integer auto-increment keys and Hatch runtime conventions (`DATA-PLAN.md`) and are **NOT** copied into unified DDL:

| Legacy Brand Studio Table | Target Unified Replacement (Week 2+ Migration) | Migration / Isolation Decision |
| :--- | :--- | :--- |
| `workspaces`, `members` | `workspaces`, `workspace_members`, `profiles` | Already superseded cleanly in `apps/api` UUID schema. |
| `brand_kits`, `brand_versions` | `brand_kits` + future clean-room `brand_dna_versions` (`BrandDNA v1.0` JSON) | Schema upgrade needed for semantic palette/typography/logo/lexical governance. |
| `assets` | `media_assets` + `media_folders` | Superseded cleanly by FastAPI `media_assets`. |
| `templates`, `deliverables`, `revisions` | `scene_templates`, `campaigns`, `deliverables`, `scene_revisions` (`SceneGraph v1.0` JSON) | Clean-room re-authoring queued for Week 2; zero Hatch Drizzle schema copied. |
| `campaigns`, `reviews`, `review_comments`, `export_records` | Clean-room campaign & hashed-token review tables (`sha256` token storage) | Replaces legacy plaintext `reviews.token` pattern during Week 2 unification. |
| `render_jobs` | Unified `render_jobs` / `processing_jobs` | Consolidates PNG + MP4/WebM render tracking in FastAPI worker queue. |
