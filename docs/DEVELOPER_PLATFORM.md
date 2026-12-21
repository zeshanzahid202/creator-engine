# Creator Engine Developer Platform (API, SDKs, CLI, Webhooks & Extensions)

## 1. Authentication, Workspace Scope & Error Contracts
- **Base URL:** `/api/v1` (OpenAPI spec at `/api/v1/openapi.json`, live route inventory at `GET /api/v1/developer/openapi-coverage`).
- **Authentication:** Bearer JWT (`Authorization: Bearer <token>`) issued via `POST /api/v1/auth/register` or `POST /api/v1/auth/login`.
- **Workspace Isolation:** Workspace-scoped routes verify membership via `get_user_workspace_role(...)` and enforce RBAC (`owner`, `admin`, `editor`, `reviewer`, `viewer`).
- **Envelope & Error Schema:** Success responses return `{"success": true, "data": ..., "message": ...}`. Validation errors return `422` (`RequestValidationError` with redacted secrets); authorization/RBAC failures return `401`/`403`; conflicts (stale review approval, locked review) return `409`; unconfigured external providers fail closed with `503`.
- **Multipart & Streaming:** Asset uploads (`POST /api/v1/media/assets/upload`, `POST /api/v1/media/upload`) use `multipart/form-data`. Media previews/exports stream via `FileResponse` / `Response`.
- **Retries, Cancellation & Timeouts:** Jobs, workflows, and batches support idempotent retry (`POST /workflows/{id}/retry`, `POST /batch/{id}/items/{item_id}/retry`) and cancellation (`POST /workflows/{id}/cancel`, `POST /batch/{id}/cancel`, `POST /video-gen/jobs/{id}/cancel`).

## 2. TypeScript & Python SDKs + CLI
- **TypeScript SDK (`packages/sdk/src/index.ts`):** `CreatorEngineClient` covers workspaces, projects, media, jobs, scenes, templates, brands, genome, writing, audio, images, video-gen, clipping, campaigns, workflows, batch, publishing, reviews, library, fonts, stock/packs, and developer webhooks/extensions.
- **Python SDK (`packages/python-sdk/`):** `CreatorEnginePythonClient` (`httpx`-based) + `creator-engine` CLI (`--json`, `--base-url`, `--token-env`, `health`, `login`, `workspaces`, `templates`, `coverage`, `scene-create`, `workflow-run`, `jobs`, `webhook-verify`).
- **Headless Example:** `packages/python-sdk/examples/headless_design_workflow.py` creates a scene from a template and exports a PNG without any UI.

## 3. Signed Webhooks & Extension Manifests
- **Signed Webhooks (`/api/v1/developer/webhooks`):**
  - SSRF protection blocks `localhost`, `127.0.0.1`, `.local`, link-local (`169.254.0.0/16`), and private IPv4/IPv6 ranges.
  - Payloads are signed using HMAC-SHA256 (`X-CreatorEngine-Signature: sha256=<hex>` over `<timestamp>.<body_bytes>`).
  - Offline mode (`offline_mode=true`) generates verifiable envelopes without silently dispatching external HTTP traffic.
- **Extension Manifests (`/api/v1/developer/extensions/validate`):**
  - Capability allowlist: `export.preset`, `scene.read`, `brand.read`, `asset.read`.
  - Forbidden capabilities (`shell.exec`, `fs.write`, `electron.ipc`, `network.unrestricted`) and untrusted `enabled: true` manifests are rejected.
