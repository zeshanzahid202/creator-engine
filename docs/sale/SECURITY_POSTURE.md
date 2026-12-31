# Creator Engine — Security Posture (`SECURITY_POSTURE.md`)

**Status:** Phase 5 — Security Hardening for exclusive-buyout readiness  
**Branch:** `fix/phase5-security-hardening`  
**Base Commit:** `5b5467c0007dd78b4d6cadf2e2b9d6be3755f432` (`chore/phase4-product-perimeter`)

---

## 1. Supported Deployment & Threat Model

- **Primary model:** Local-first single-operator creative workstation (`apps/studio` on `:3002`, `apps/api` on `127.0.0.1:8000`, SQLite DB, optional Electron shell) plus a static marketing/private-demo website (`apps/website` on `:3000`).
- **Assets protected:** Operator credentials (Argon2id hashes), JWT session tokens, user project media/exports, and optional BYOK provider keys (Fernet-encrypted vault).
- **Explicit non-goal:** Creator Engine is **not** deployed as a public multi-tenant SaaS in Phase 5. Public self-registration is disabled by default.
- **Included perimeter only:** Archived `apps/dashboard/` and excluded `apps/brand-studio/` are outside this hardening scope.

---

## 2. Authentication, Registration & Operator Sign-In

- **Public self-registration:** **DISABLED by default** (`ALLOW_PUBLIC_REGISTRATION=false`). `POST /api/v1/auth/register` returns `HTTP 403` unless explicitly enabled.
- **Marketing website `/signup`:** Redirects to `/contact` (`Request a Private Demo`). `/login` is labelled **Local / Demo Operator Sign In** and targets `127.0.0.1:8000`.
- **How a local/demo operator signs in after Phase 5:**
  ```powershell
  # 1. Provision an operator account locally (min 10-char password; never logged)
  python scripts/create_operator.py --email operator@local.test --name "Local Operator"

  # 2. Sign in via POST /api/v1/auth/login or Studio login screen
  ```
- **Password hashing:** RFC-9106 Argon2id (`m=65536, t=2, p=2`) with constant-time `dummy_password_verify()` to reduce email-enumeration timing differences.
- **JWT signing & revocation:** Pinned `HS256`, required claims (`exp`, `sub`, `iat`, `iss`, `aud`, `jti`), `ACCESS_TOKEN_EXPIRE_MINUTES=60` default, fail-closed `Settings.validate_auth_config()` requiring `SECRET_KEY >= 32` chars and rejecting known placeholders. Logout persists `jti` in `RevokedToken` table.

---

## 3. Endpoint Auth Matrix Summary (Verified Live OpenAPI)

- **Total live operations:** `225` across `205` paths (`24` endpoint files).
- **Authenticated (`Bearer` JWT + workspace/RBAC guards):** `191` operations.
- **Without OpenAPI security scheme:** `34` operations, explicitly classified:
  - Health & metadata (`5`): `GET /`, `/api/v1/health`, `/api/v1/ready`, `/api/v1/health/media-license`, `/api/v1/modules/manifest`
  - Auth (`2`): `POST /api/v1/auth/login` (rate-limited), `POST /api/v1/auth/register` (disabled by default, `403`)
  - Read-only public catalogs/assets (`24`): audio catalog/presets/preview, elements, fonts, media/video-effects, stock/packs, developer examples/openapi-coverage, workflow recipes
  - Stateless validation helpers (`3`): `POST /api/v1/batch/preview-csv`, `POST /api/v1/developer/extensions/validate`, `POST /api/v1/workflows/validate-dag` (no DB write, no file I/O, rate-limited)
- **Unknown remaining:** `0`.

---

## 4. CORS, Headers & Browser Surface

- **CORS default allowlist (`apps/api/app/config/settings.py`):** Explicit origins only — `http://localhost:3000`, `http://localhost:3002`, `http://127.0.0.1:3000`, `http://127.0.0.1:3002`.
- **Archived/wildcard origins removed:** `:3001` and `:3003` removed from default `ALLOWED_ORIGINS`; `CORS_ORIGIN_REGEX` default changed to `""` (empty) so arbitrary localhost ports cannot use `allow_credentials=True`.
- **API security headers (`SecurityAndRateLimitMiddleware`):** `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: camera=(), microphone=(), geolocation=()`, and `Content-Security-Policy: default-src 'none'; frame-ancestors 'none'` on `/api/*` (excluding `/openapi.json`).
- **Rate limits:** Bounded in-memory sliding-window limiter (`auth`: tightened from 40 to **15 req / 60s**, `providers_live`: 45/60s, `external_assets`: 45/60s, `upload_import`: 60/60s, `heavy_render`: 60/60s, `default`: 600/60s) plus per-IP+email `AUTH_RATE_LIMIT_PER_MINUTE=10` inside `auth.py`.

---

## 5. File, Media, Command & Data Safety

- **Subprocess execution:** Verified zero `shell=True` calls in `apps/api`, `apps/worker`, and `engines/`. FFmpeg/FFprobe (`engines/rendering/utils/ffmpeg_base.py`) and local TTS (`engines/intelligence/local_tts.py`) use `asyncio.create_subprocess_exec` argument arrays.
- **Path containment & uploads:** `apps/api/app/core/storage_security.py` enforces `realpath`, `commonpath`, `..` rejection, ADS blocking, Windows reserved device names, and magic-byte validation blocking `MZ`, `ELF`, `#!`, `<?php`, `<html`, `<script`, and `<svg`.
- **XSS review:** `apps/studio/src/components/ProductionPanels.tsx:596` renders markdown exclusively through `renderSafeMarkdownHtml()` (DOMParser sanitizer).
- **Error redaction:** Global `RequestValidationError` handler strips raw `input` and passes messages through `redact_secrets()`; unhandled `500` responses return generic message + `request_id` only.
- **Secrets scan:** Zero tracked `.env`, `.db`, `.sqlite`, `.pem`, or `.key` files in current tree or git history. Single regex hit in `tests/test_step28_hardening_gate.py:26,28` confirmed to be a fake test fixture (`sk-testsecret...`).

---

## 6. Known Remaining Risks & Phase 6 Handover

1. **Browser token storage (`localStorage`):** `apps/website/src/pages/Login.jsx` and Studio store the short-lived `60`-min JWT in `localStorage`. Migrating to `httpOnly; Secure; SameSite` cookies (and OS keychain in Electron) is recommended prior to any public multi-user hosting.
2. **In-memory rate limiter:** Effective for single-process local/demo deployment; multi-worker public hosting requires shared Redis-backed limiting.
3. **Contact form (`apps/website/src/pages/Contact.jsx`):** Local static preview only (no backend submission email wired; honest notice displayed).
4. **FFmpeg licensing & unsigned desktop RC:** Handed to **Phase 6** (packaging, LGPL FFmpeg build, code signing, `@unierax/*` scope and Electron `appId` rename, `brand-studio` legal audit).
5. **Security contact:** No public security email exists in the repo; add one only when the buyer/founder designates a real monitored address.
