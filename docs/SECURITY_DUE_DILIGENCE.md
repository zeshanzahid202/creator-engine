# Creator Engine — Comprehensive Security Due Diligence Report (`docs/SECURITY_DUE_DILIGENCE.md`)

**Audit Date:** 2026-12-16  
**Codebase Audited:** `Creator Engine v1.0.0-RC.1` (`apps/api`, `apps/studio`, `engines/`, `scripts/`, Git history `aa68e00..HEAD`)  
**Testing Policy:** Zero destructive external testing performed; all exploit/isolation verification run locally via `tests/test_security_matrix.py` inside `48 passed, 1 skipped` pytest run + direct source & Git diff audit.

---

## 1. Security Architecture & Control Verification Matrix

| Security Domain | Implemented Controls & File Evidence | Automated Test Evidence | Status |
| :--- | :--- | :--- | :---: |
| **Password Hashing** | RFC-9106 **Argon2id** (`m=65536`, `t=2`, `p=2`, 16-byte CSPRNG salt, constant-time verify) in `apps/api/app/core/auth.py` | `test_auth_and_jwt_security_matrix` | **Verified** |
| **JWT & Session Revocation** | Explicit algorithm whitelist (`HS256`/`HS512`, `verify_signature=True`), `exp`/`jti` checks, DB-persisted `RevokedToken` logout blocklist | `test_auth_and_jwt_security_matrix` | **Verified** |
| **Tenant & RBAC Isolation** | 5-role matrix (`owner`, `admin`, `editor`, `reviewer`, `viewer`), strict server-side `get_user_workspace_role()`, zero `local_dev_bypass` | 4-tenant IDOR matrix across `/projects`, `/media`, `/clipping/*`, `/campaigns`, `/scenes`, `/reviews`, `/workflows`, `/batch` | **Verified** |
| **Path Traversal & File Uploads** | `resolve_safe_storage_path()` (`realpath` containment + `..` / NUL rejection), filename regex sanitization, container magic-byte checks blocking PE/ELF/PHP/HTML/`<script>`/`<svg>` | `test_storage_and_upload_security` | **Verified** |
| **AI Provider Credential Hygiene** | `_is_valid_secret()` rejects default placeholders (`your-`, `replace-`, `<16` chars); zero hardcoded third-party LLM keys; offline errors fail closed | `test_provider_registry.py` / `test_creative_production.py` | **Verified** |
| **Subprocess & Media Execution** | `ffmpeg_base.py` executes argument vectors (`create_subprocess_exec`, no shell=True string interpolation) with bounded timeouts | `ffmpeg` runtime tests + audio/video tests | **Verified** |
| **Dependency Vulnerabilities** | `npm audit --json` run `2026-12-16`: `0` vulnerabilities (`0` low, `0` mod, `0` high, `0` critical) | Live `npm audit --json` output | **Verified** |
| **Git History Secret Scan** | Regex scan across full commit diffs (`aa68e00..HEAD`) for `sk-*`, `AIzaSy*`, `ghp_*`, RSA private keys: **`0` hits** | Live `git log -p --all` regex check (`2026-12-16`) | **Verified** |

---

## 2. Classified Security Findings Register (Critical -> Informational)

| ID | Severity | Affected Component | Finding & Supporting Evidence | Impact | Remediation / Control Posture | Residual Risk |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: |
| **SEC-01** | **Low** | `tests/test_security_matrix.py` / `.env.example` | Pytest emits `InsecureKeyLengthWarning` because the test fixture uses a 48-byte `SECRET_KEY` (`< 64` bytes recommended by RFC 7518 Sec. 3.2 for `HS512`). | None in prod **if** deployers follow `INSTALLATION.md` `token_hex(64)` (`128` hex chars); weak test-length keys weaken HMAC strength if copied to prod. | `INSTALLATION.md` specifies `secrets.token_hex(64)`; independent Day 12 boot used 64-char key cleanly. Enforce `min_length=64` check in `settings.validate_auth_config()` for `production` before buyer SaaS launch. | **Low** |
| **SEC-02** | **Medium** | `apps/api/app/main.py` (`CORSMiddleware`) | `allow_methods=["*"]` and `allow_headers=["*"]` paired with `allow_credentials=True` while restricting `allow_origins=settings.ALLOWED_ORIGINS`. | Mild overly broad header allowance if misconfigured wildcard origin is ever supplied by operator. | Explicitly restrict `allow_methods` (`GET,POST,PUT,PATCH,DELETE,OPTIONS`) and explicit `allow_headers` (`Authorization,Content-Type`) during buyer hardening. | **Low–Medium** |
| **SEC-03** | **Medium** | Authentication Rate Limiting | Auth throttling operates in-process per server worker without distributed Redis state. | Single-container local/SMB deploys are protected; multi-replica Kubernetes clusters would split rate counters across pods. | Document Redis-backed rate limiter adapter as a buyer production-hardening task in `CREATOR_ENGINE_SECURITY_REMEDIATION_PLAN`. | **Medium (Multi-Node)** |
| **SEC-04** | **Medium** | `apps/studio` SVG Preview / Download Surface | While untrusted `.svg` uploads are blocked in `storage_security.py`, generated scene `.svg` previews serialize text layers via XML escaping. | Low XSS risk if rendered cleanly via `<img src>` or escaped XML, but buyers embedding inline `<svg>` in shared origins should audit Content-Security-Policy headers. | Serve generated exports with `Content-Disposition: attachment` or isolated object-storage domain with strict CSP (`script-src 'none'`). | **Low–Medium** |
| **SEC-05** | **Medium** | Resource Exhaustion (DoS) Bounds | Heavy synchronous `batch/execute` or large video transcoding runs without a hard concurrent job semaphore beyond single request async bounds could saturate an 8 GB node. | Concurrent large video renders or 1,000-row batch CSVs can cause CPU/memory contention. | Add max CSV row limit (`<=100` in sync path) + Celery/Redis job queue for multi-tenant SaaS scale. | **Medium** |
| **SEC-06** | **Info** | `apps/brand-studio/` (Quarantined Legacy) | Legacy prototype retains historical dev schemas/files outside `v1.0.0-RC.1` build boundary. | Excluded completely from `creator-engine-v1.0.0-RC.1.zip` and `SBOM_RELEASE_RC1.cdx.json`. | Zero exposure in transferable clean-room release (`has_brand_studio: False`). | **None in Deliverable** |

**Explicit Security Honesty Statement:** Automated security tests passing (`48 passed, 1 skipped`) verify specific isolation, JWT, and path-traversal invariants on tested endpoints, **not** an external third-party CREST/OSCP penetration test. Public SaaS launch requires external pen-testing, Redis rate limiting, and S3 pre-signed URL offload.
