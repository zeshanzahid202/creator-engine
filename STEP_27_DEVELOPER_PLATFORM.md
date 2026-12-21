# STEP 27 — Complete Developer Platform: API, SDKs, CLI, Events & Extensions

**Date:** 2026-12-21  
**Branch:** `dev/acquisition-mvp`  
**Status:** `REVIEW REQUIRED`

## 1. Summary of Changes

1. **Signed Webhooks, Extension Manifests & OpenAPI Coverage ([developer.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/api/v1/endpoints/developer.py), [router.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/apps/api/app/api/v1/router.py)):**
   - Mounted `/api/v1/developer`:
     - **Signed Webhooks:** `GET/POST /webhooks`, `DELETE /webhooks/{hook_id}`, `POST /webhooks/{hook_id}/test-dispatch` with SSRF blocking (`localhost`, `127.0.0.1`, `.local`, private/link-local IPs), HMAC-SHA256 signatures, idempotency deduplication, redacted delivery logs, and offline-safe envelope generation (`offline_mode=true` never silently dispatches externally).
     - **Extension Manifests:** `POST /extensions/validate` & `GET /extensions/examples` enforcing capability allowlists (`export.preset`, `scene.read`, `brand.read`, `asset.read`), rejecting dangerous capabilities (`shell.exec`, `fs.write`, `electron.ipc`, `network.unrestricted`), and requiring untrusted extensions to default to `enabled=false`.
     - **OpenAPI Coverage:** `GET /openapi-coverage` enumerating all `/api/v1` operations dynamically from `app.openapi()`.

2. **Installable Local Python SDK & CLI ([pyproject.toml](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/python-sdk/pyproject.toml), [client.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/python-sdk/creator_engine_sdk/client.py), [cli.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/python-sdk/creator_engine_sdk/cli.py)):**
   - Built `creator-engine-sdk` (`CreatorEnginePythonClient`, `verify_webhook_signature`, `CreatorEngineError`) and `creator-engine` CLI (`--json`, `--base-url`, `--token-env`, `health`, `login`, `workspaces`, `templates`, `coverage`, `scene-create`, `workflow-run`, `jobs`, `webhook-verify`).
   - Added headless example [headless_design_workflow.py](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/python-sdk/examples/headless_design_workflow.py) (creates a scene and exports PNG without any UI).

3. **TypeScript SDK & Platform Docs ([index.ts](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/packages/sdk/src/index.ts), [DEVELOPER_PLATFORM.md](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/docs/DEVELOPER_PLATFORM.md)):**
   - Added `listWebhooks`, `registerWebhook`, `revokeWebhook`, and `validateExtensionManifest` to `CreatorEngineClient`.
   - Documented auth, workspace scope, pagination, multipart streaming, error schemas, retries/cancellation, webhooks, and extensions.

## 2. Verification Results

| Check | Command | Result |
|---|---|---|
| Step 27 Pytest Suite | `python -m pytest tests/test_step27_developer_platform.py -v --tb=short` | **1 passed in 13.20s** |
| CLI Help & Signature Verify | `python -m creator_engine_sdk.cli --help` + `webhook-verify` in pytest | **Exit 0 (valid) / Exit 2 (tampered)** |
| Studio TypeScript Check | `npm run typecheck:studio` | **0 errors** |
| TS Contract Verification | `node tests/test_ts_contracts.mjs` | **Passed** |

## 3. Evidence Artifacts

- [docs/DEVELOPER_PLATFORM.md](docs/DEVELOPER_PLATFORM.md)
- [audit_evidence/step-27/README.md](audit_evidence/step-27/README.md)
- [tests/test_step27_developer_platform.py](tests/test_step27_developer_platform.py)
