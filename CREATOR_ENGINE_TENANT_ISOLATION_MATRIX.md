# CREATOR ENGINE — TENANT ISOLATION MATRIX (DAY 3)

**Date:** December 7, 2026  
**Enforcement Model:** SQLite application-layer membership and ownership verification (`get_user_workspace_role`, `assertWorkspace`) backed by SQLite `PRAGMA foreign_keys = ON`. *(PostgreSQL RLS is not active or claimed on local SQLite runtime.)*

---

## 1. Clipping Endpoints (`/api/v1/clipping/*`) Authorization Audit

All 9 data/mutation/preview endpoints (plus `/ollama/status`) were verified against Tenant A vs. Tenant B and Viewer roles in `tests/test_security_matrix.py`:

| Endpoint | Authorization Enforcement | Unauth Result | Cross-Tenant Result | Authorized Result |
| :--- | :--- | :---: | :---: | :---: |
| `POST /clipping/analyze` | Derives `asset.workspace_id`; rejects `req.workspace_id != asset.workspace_id`; requires `owner/admin/editor`. | `401` | `403` | `202 Accepted` |
| `GET /clipping/status/{job_id}` | Looks up `ProcessingJob` -> verifies `get_user_workspace_role(job.workspace_id, user, db)`. | `401` | `403` | `200 OK` |
| `GET /clipping/transcript/{media_asset_id}` | Resolves `MediaAsset.workspace_id` -> `get_user_workspace_role`. | `401` | `403` | `200 OK` |
| `PUT /clipping/transcript/segments/{segment_id}` | Resolves parent `Transcript` / `MediaAsset` workspace; requires `owner/admin/editor`. | `401` | `403` | `200 OK` |
| `GET /clipping/candidates/{media_asset_id}` | Resolves `MediaAsset.workspace_id` -> `get_user_workspace_role`. | `401` | `403` | `200 OK` |
| `PUT /clipping/candidates/{candidate_id}` | `_resolve_candidate_context` resolves authoritative `ws_id`; requires `owner/admin/editor`. | `401` | `403` | `200 OK` |
| `POST /clipping/candidates/{candidate_id}/approve` | `_resolve_candidate_context` resolves `ws_id` + real `asset.project_id` (removed `"default"` workspace bug); requires `owner/admin/editor/reviewer`. | `401` | `403` | `200 OK` |
| `POST /clipping/candidates/{candidate_id}/reject` | `_resolve_candidate_context` + requires `owner/admin/editor/reviewer`. | `401` | `403` | `200 OK` |
| `GET /clipping/candidates/{candidate_id}/preview` | Added missing `Depends(get_current_user)` + `get_user_workspace_role` + `resolve_safe_storage_path(STORAGE_PREVIEWS, ...)` + `Range` validation (`416`). | `401` | `403` | `200 / 206` |

---

## 2. Core API Resource Isolation Summary

| Resource Domain | Routes Verified | Tenant A -> Tenant B Result | Viewer Mutation Result |
| :--- | :--- | :---: | :---: |
| **Workspaces** | `GET /workspaces/{id}`, `GET /workspaces/{id}/members`, `POST /workspaces/` (`plan_tier="free"`) | `403` | `422` on `"owner"` role |
| **Projects** | `GET /projects/{id}`, `PATCH /projects/{id}`, `DELETE /projects/{id}`, `POST /projects/` | `403` | `403` |
| **Media Assets** | `GET /media/{id}`, `GET /media/{id}/thumbnail`, `GET /media/{id}/stream`, `POST /media/upload` (`project_id`/`folder_id` linkage check) | `403` | `403` |
| **Processing Jobs & Exports** | `GET /jobs/{id}`, `POST /jobs/{id}/cancel`, `POST /exports/` (cross-project check), `GET /exports/{id}/download` | `403` | `403` |
| **Notifications** | `GET /notifications/`, `POST /notifications/{id}/read` (`Notification.user_id == user.user_id`, workspace verified) | Empty (`[]`) / `403` / `404` | User-scoped only |
| **Brand Studio (`apps/brand-studio`)** | `getBootstrap`, `listBrandKits`, `listAssets`, `listCampaigns`, `getCampaign`, `getRevision`, `validateRevision`, `listReviews`, `startRender`, `completeRender`, `failRender`, `listRenders`, `buildExport`, `listExports`, `GET /api/blobs/*` | `403` (and `401` unauth) | `403` |
