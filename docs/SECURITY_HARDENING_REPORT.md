# Creator Engine — Security Hardening Report (`docs/SECURITY_HARDENING_REPORT.md`)

**Assessment Date:** 2026-12-14  
**Scope:** Clean-room API (`apps/api`), Engines (`engines/`), Worker (`apps/worker`), Clean-Room Studio (`apps/studio`), Quarantine Boundary (`apps/brand-studio`), and NPM/Python dependency trees.

---

## 1. Implemented Security Controls Verified in Day 6

| Surface | Control Implemented | Evidence / Verification |
| :--- | :--- | :--- |
| **Authentication & Passwords** | RFC-9106 Argon2id (`m=65536, t=2, p=2`) constant-time hash verification + explicit HS256/HS512 JWT validation + token revocation (`RevokedToken`). Zero dev auth bypasses. | `tests/test_security_matrix.py` (`4/4` passed) |
| **Tenant & Workspace Isolation** | Every endpoint under `/workflows`, `/batch`, `/brands`, `/scenes`, `/writing`, `/campaigns`, `/audio`, `/media`, `/projects`, `/reviews`, `/clipping` enforces `get_user_workspace_role()`. Shared `resolve_workspace_project_id()` checks project-to-workspace ownership (`403` on cross-tenant ID). | Verified in `tests/test_day6_engines_and_workflows.py` (Tenant B blocked `403` on `/workflows/{id}/cancel`, `/batch/{id}`, `/exports/{id}/download`) |
| **Foreign Key & Path Containment** | `resolve_safe_storage_path()` blocks directory traversal (`..`, absolute escape) for all generated workflow, batch, scene, audio, and video timeline files. Scene `assetId` validator rejects traversal strings cleanly (`422`). | `tests/test_scene_graph_v1.py`, `apps/api/app/core/storage_security.py` |
| **SQLite FK Consistency** | Added explicit `await db.flush()` barriers after parent `SceneDocument` and `Export` writes in `workflows.py` and `batch.py` before child `WorkflowRun` / `BatchJob` / `BatchItem` rows flush. Found and fixed during live browser QA against `PRAGMA foreign_keys=ON`. | Live Browser QA `POST /workflows/execute` & `POST /batch/execute` -> HTTP `201` (`0` console errors) |
| **AI Secret & Honesty Hygiene** | Zero hardcoded API keys (`GEMINI_API_KEY`, `AI_PROVIDER_API_KEY` read strictly from env, never returned or placed in URLs — Gemini key sent via `x-goog-api-key` header). Missing keys return `HTTP 503` instead of fake AI outputs. | `test_gemini_provider_transparency_and_opt_in_fallback` |
| **Safe Media Execution** | Zero `shell=True` subprocess invocations. All FFmpeg commands pass explicit argument arrays. `compose_video_timeline` renders overlay text as isolated temp PNG in `TemporaryDirectory()` instead of passing raw user text into shell or complex drawtext strings. | `engines/rendering/video_composer.py` |
| **NPM Supply-Chain Audit** | `npm audit` (monorepo root) = **`0` vulnerabilities**; `npm --prefix apps/brand-studio audit` = **`0` vulnerabilities**. | Executed in `task-1730` (`RC=0`) |
| **Quarantine Boundary** | `git grep -i "@hatch"` across `apps/studio`, `packages`, `engines`, `apps/api` returned **0 hits** (`HATCH_RC=1`). Unverified `apps/brand-studio` code remains strictly isolated. | Executed cleanly after Day 6 edits |

---

## 2. Residual Security & Operational Risks Requiring Pre-Acquisition Attention

1. **JWT Secret Entropy Warning in Test Fixture:** PyJWT emitted `InsecureKeyLengthWarning` for a 48-byte HS512 key in `tests/test_security_matrix.py`; production deployments must enforce >= 64-byte `SECRET_KEY` values when using HS512.
2. **FastAPI Unhandled Exception CORS Header Stripping:** As observed during the live QA pass before fixing the SQLite FK flush bug, Starlette's outer exception path on unhandled HTTP `500` can omit `Access-Control-Allow-Origin` depending on middleware order. Adding a safe JSON handler or middleware ordering fix is recommended in deployment hardening.
3. **Python PyPI Advisory Audit:** Offline environment relies on pre-installed Python packages (`pip-audit` not run online to respect strict PKR 0 / offline constraints); buyers should run `pip-audit` against locked requirements during CI onboarding.
4. **Rate Limiting & Edge WAF:** In-process auth rate limiting should be backed by Redis/API gateway limits prior to public multi-tenant hosting.
