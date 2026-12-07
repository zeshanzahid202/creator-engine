# CREATOR ENGINE — SECURITY REMEDIATION & IP LICENSING PLAN

**Document Version:** 1.0  
**Date:** December 7, 2026  
**Status:** Planning Only — Pending Founder Approval  
**Grounded In:** [CREATOR_ENGINE_MASTER_AUDIT_REPORT.md](file:///c:/Users/muhmmad%20zeshan%20zahid/OneDrive/Desktop/03-UniEraX-Creator-Engine/CREATOR_ENGINE_MASTER_AUDIT_REPORT.md) (Sections 17, 19, 20)

---

## 1. Objective & Security Baseline

During the audit, live isolated testing and static inspection confirmed **five Critical**, **four High**, **three Medium**, and **three Low** security vulnerabilities, alongside **three high/medium IP and licensing blockers**. **No buyer due diligence can pass until 100% of Critical and High items below are remediated and verified by automated regression tests.**

---

## 2. Critical & High Security Remediation Matrix

### 2.1 CRITICAL-01: Complete JWT Signature Verification Bypass
- **Audit Evidence:** `apps/api/app/core/auth.py:33-51` checks a flawed `SUPABASE_SERVICE_ROLE_KEY.startswith("eyJhbGci...")` condition and falls back to `jwt.decode(token, options={"verify_signature": False})`. Live test proved `alg: none` and wrong-secret HS256 JWTs returned `HTTP 200` on `/api/v1/auth/me`.
- **Remediation Specification:**
  1. Remove `verify_signature: False` entirely—never permit unverified token decoding in any code path.
  2. Enforce explicit allowlist `algorithms=["HS256"]` (for local/self-hosted issuer using `settings.SECRET_KEY`) or `algorithms=["RS256", "ES256"]` against a configured Supabase/OIDC JWKS URL (`SUPABASE_JWT_SECRET` or JWKS public keys—never inspect `SUPABASE_SERVICE_ROLE_KEY` prefix).
  3. Require claims `options={"require": ["exp", "sub", "iat"]}` plus exact `audience` and `issuer` validation.
  4. On startup, raise `RuntimeError` if `len(settings.SECRET_KEY) < 32` or if `settings.SECRET_KEY` equals the known default `"0123456789abcdef0123456789abcdef"`.
- **Verification Test:** Automated pytest security test sending (a) `alg: none` token, (b) valid-format token signed with wrong secret, (c) expired token -> all **MUST return `HTTP 401`**.

### 2.2 CRITICAL-02: Passwordless Login & Silent Account Takeover
- **Audit Evidence:** `apps/api/app/api/v1/endpoints/auth.py:37-151` discards `req.password` in `/auth/register` and never verifies passwords in `/auth/login`. Live test logged into `audit@test.local` with `"COMPLETELY_WRONG_PASSWORD"` (`HTTP 200`).
- **Remediation Specification:**
  1. Add `password_hash: Mapped[str]` (`nullable=False` for password accounts) to `Profile`/`User` model via Alembic migration.
  2. Hash passwords with **Argon2id** (`argon2-cffi` or `pwdlib[argon2]`, MIT). Enforce minimum 10-character password policy.
  3. On `POST /auth/login`, verify password with constant-time Argon2 verification (`verify()`). Return uniform `"Invalid email or password"` (`HTTP 401`) for both unknown emails and bad passwords (preventing account enumeration).
  4. Remove auto-registration inside `/auth/login` (`auth.py:111-135`).
  5. Implement server-side refresh token table (`refresh_tokens` storing SHA-256 token hashes) so `POST /auth/logout` revokes active sessions.
- **Verification Test:** Pytest asserting `POST /auth/login` with wrong password returns `HTTP 401`; non-existent email returns `HTTP 401` and creates 0 rows; revoked refresh token fails renewal.

### 2.3 CRITICAL-03: Default-Open Local Auth Bypass (Both Backend & Frontend)
- **Audit Evidence:** `apps/api/app/core/dependencies.py:42-61` (`AUTH_ALLOW_LOCAL_DEV_BYPASS` defaults `true` in `settings.py:47`, returning `creator@unierax.io` `owner` with no header, verified live); `apps/dashboard/src/contexts/AuthContext.jsx:24-52` silently auto-logs into hardcoded mock `Muhammad Zeshan` when unauthenticated or on error.
- **Remediation Specification:**
  1. Remove `AUTH_ALLOW_LOCAL_DEV_BYPASS` and `LOCAL_DEV_USER_ID` from production/standard runtime paths entirely. (Any dev fixture seeding belongs strictly in an explicit CLI seed script, never inside request dependencies.)
  2. Remove `Profile` auto-provisioning inside `get_current_user` (`dependencies.py:29-37`). Unknown `sub` must return `HTTP 401`.
  3. Strip mock auto-login fallback from frontend `AuthContext.jsx`; redirect unauthenticated users cleanly to `/login` (with optional one-click seeded demo login button visible *only* when `VITE_DEMO_MODE=true`).
- **Verification Test:** Unauthenticated `GET /api/v1/auth/me` and `GET /api/v1/workspaces/` return `HTTP 401`.

### 2.4 CRITICAL-04: Brand Studio Zero Authentication & Self-Asserted `memberId`
- **Audit Evidence:** `apps/brand-studio/client/src/App.tsx:88-101` renders an `"Acting as"` dropdown; `apps/brand-studio/server/src/actions.ts:45-56` trusts client-sent `memberId`; 13+ actions (`completeRender`, `failRender`, `listBrandKits`, `getCampaign`, `listReviews`, etc.) perform zero auth/workspace verification.
- **Remediation Specification:**
  1. **Phase A (Immediate Recovery Before Unification):** Add Express session/JWT auth middleware verifying `Authorization: Bearer <jwt>` on `POST /actions` (except explicit public token-review actions `getReviewByToken`, `addReviewComment`, `decideReview`). Derive `actor` (`userId`, `workspaceId`, `role`) strictly from verified session/DB membership—**never** accept `memberId` or `workspaceId` unverified from request body.
  2. Require authenticated workspace + ownership validation on `completeRender`, `failRender`, `listBrandKits`, `listAssets`, `listCampaigns`, `getCampaign`, `getRevision`, `validateRevision`, `listReviews`, `listRenders`, `listExports`, and `rewriteText`.
  3. Block `failRender` from transitioning a `done` render job back to `failed`.
  4. **Phase B (Target Unified State):** Retire `apps/brand-studio/server` once its routes are served by authenticated `apps/api` FastAPI endpoints.
- **Verification Test:** Calling `POST /actions` without valid Bearer JWT returns `HTTP 401`; passing another workspace's `campaignId` or `jobId` returns `HTTP 403`.

### 2.5 CRITICAL-05: Cross-Tenant IDOR & Unauthenticated Preview in `/clipping/*`
- **Audit Evidence:** `apps/api/app/api/v1/endpoints/clipping.py:49-386` omits `get_user_workspace_role` on 9 routes and omits `get_current_user` on `/candidates/{candidate_id}/preview` (`L315`). Verified live: unrelated user queued jobs (`202`), read transcripts/candidates (`200`), and unauthenticated request downloaded MP4 (`200`).
- **Remediation Specification:**
  1. Add `Depends(get_current_user)` to `GET /clipping/candidates/{candidate_id}/preview`.
  2. On every `/clipping/*` route, look up the target `MediaAsset`, `ProcessingJob`, `TranscriptSegment`, or `ClipCandidate`, resolve its authoritative `workspace_id` from DB (ignoring client-supplied `req.workspace_id`), and invoke `await require_workspace_role(db, user, workspace_id, allowed_roles)`.
  3. Fix `approve_candidate` (`clipping.py:282-283`) to use `asset.project_id` (nullable `Clip.project_id`) and `asset.workspace_id` instead of stuffing `media_asset_id` into `project_id` and `"default"` into `workspace_id`.
  4. Harden `Range` header parsing (`L338-339`) against non-integer values (`HTTP 416 Range Not Satisfiable`).
- **Verification Test:** Cross-tenant tests on all 10 `/clipping/*` routes return `HTTP 403`; unauthenticated `/preview` returns `HTTP 401`.

### 2.6 HIGH-01: Public Exposure of Private Blobs (`/blobs`)
- **Audit Evidence:** `apps/brand-studio/server/src/server.ts:48` mounts `app.use("/blobs", express.static(blobsDir))` publicly, exposing private assets and `.meta.json` sidecars.
- **Remediation Specification:**
  1. Remove `app.use("/blobs", express.static(...))`.
  2. Serve assets/renders strictly via authenticated endpoints (`GET /api/v1/assets/{id}/content`, `GET /api/v1/exports/{id}/download`, or `GET /api/v1/reviews/{token}/asset/{id}` scoped only to the single approved/submitted revision's referenced assets).
  3. Never store or serve `.meta.json` inside web-accessible directories.

### 2.7 HIGH-02: Upload Magic-Byte Bypass, Thumb Unvalidated & Cross-Workspace Linkage IDOR
- **Audit Evidence:** `media_and_jobs.py:105-206` checks extension only (never calls `validate_file_header()`) and accepts `project_id`/`folder_id` without checking workspace ownership. `actions.ts:491-525` trusts client `mime` and leaves `thumbBase64` uncapped.
- **Remediation Specification:**
  1. Read first 512 bytes of every uploaded stream **before** writing full file to disk; verify magic bytes match allowed container (`ftyp` at offset 4 for MP4/MOV, `0x1A45DFA3` EBML for WebM/MKV, PNG `89504E47`, JPEG `FFD8FF`, WebP `RIFF....WEBP`). Reject mismatches with `HTTP 400`.
  2. Verify `project_id` and `folder_id` belong to `workspace_id` before inserting `MediaAsset`/`Asset`.
  3. Sanitize filenames (`os.path.basename` + strict regex `[a-zA-Z0-9._-]`) before storing and before setting `Content-Disposition`.
  4. Validate `updateBrandKit`'s `logoAssetId` belongs to `actor.workspaceId` (missing in `actions.ts:449-454`).

### 2.8 HIGH-03: Unmitigated Path Containment in Worker & Blob Store
- **Audit Evidence:** `media_probe_handler.py:44` probes `payload.get("file_path")` unchecked; `apps/brand-studio/sdk/index.ts:88-108` allows `..` in `safeKey`, lacks `path.sep` on `startsWith`, and omits containment check in `delete()`.
- **Remediation Specification:**
  1. Ignore arbitrary `file_path` in job payloads—always resolve storage path from authoritative DB `Asset.storage_key`.
  2. Implement a shared `resolve_safe_storage_path(root_dir, relative_key)` helper in Python & TypeScript: reject `..`, null bytes, and absolute paths; assert `os.path.realpath(target).startswith(os.path.realpath(root_dir) + os.sep)`.
  3. Fix `engines/transcription/preprocessing/audio_extractor.py:19-20` temp WAV collision by writing to unique `tempfile.NamedTemporaryFile(dir=STORAGE_TEMPORARY, suffix=".wav")` or `{job_id}.wav`.

### 2.9 HIGH-04: Privilege Escalation in Workspace Roles & Plan Tier
- **Audit Evidence:** `apps/api/app/core/auth.py:62` uses `"owner" in user_role`; `workspaces.py:63,182` lets users self-assign `plan_tier="agency"` and lets `admin` assign `role="owner"`.
- **Remediation Specification:**
  1. Replace substring check with exact set membership (`user_role == "owner"` or explicit `ROLE_PERMISSIONS[Role(user_role)]`).
  2. Validate `role` against `Literal["admin", "editor", "designer", "copywriter", "reviewer", "viewer"]` when adding members—block non-owners from creating `owner`.
  3. Force `plan_tier="free"` (or configured self-hosted default) on `POST /workspaces/` creation; remove placeholder `Profile` auto-creation from `/members` in favor of `WorkspaceInvitation` tokens.

---

## 3. Medium & Low Security Remediations

| ID | Finding | Remediation Action |
| :--- | :--- | :--- |
| **MED-01** | Open review token leak (`listReviews` returns raw tokens) & post-decision comment spam (`actions.ts:1171,1245`) | Store only `SHA-256(token)` in `reviews.token_hash`; return raw token **only once** upon `submitReview`; enforce `!review.decision && expiresAt > now` on `addReviewComment`; generate 256-bit `crypto.randomBytes(32).toString("base64url")` tokens. |
| **MED-02** | CSV / Formula injection (`actions.ts:1457,1493-1504`) | Update `csvEsc()` to prefix values beginning with `=`, `+`, `-`, `@`, `\t`, `\r` with `'`. |
| **MED-03** | Missing rate limits, `err.message` leakage, permissive CORS/CSP, `Content-Disposition` injection | Implement rate limiting (10/min auth, 20/min compute jobs, 60/min general); sanitize `Content-Disposition` filename; enable strict CSP & origin allowlist; return generic error codes without stack/SQLite strings; add `>=100` word/layer caps. |
| **LOW-01** | `react-router-dom` CVEs (`GHSA-x8j4-g9rr-8j87`, `GHSA-wrjc-x8rr-h8h6`) | Upgrade `react-router-dom` to patched `^7.18.7+` in unified `apps/studio` and `apps/showcase` (`npm audit` = 0 high/critical). |
| **LOW-02** | Raw `X-Request-ID` log forging (`request_id.py:9`) | Validate incoming `X-Request-ID` matches UUIDv4 regex; otherwise generate fresh `uuid4()`. |
| **LOW-03** | SQLite FKs disabled (`database.py`, `sdk/index.ts:63`) | Execute `PRAGMA foreign_keys = ON;` on every SQLite connection. |

---

## 4. IP Provenance & Commercial Licensing Verification Process

### 4.1 Eliminating the GPLv3 FFmpeg Copyleft Risk
- **Problem:** Installed FFmpeg (`BtbN.FFmpeg.GPL`) is compiled with `--enable-gpl --enable-version3` (`libx264`/`libx265`), contradicting `docs/OPEN-SOURCE-AUDIT.md:35` and `ffmpeg_base.py:28,44`.
- **Remediation Process:**
  1. Refactor `engines/rendering/` codec selection via `VIDEO_ENCODER` env config: default to **LGPL-compatible H.264 (`libopenh264`, BSD-2-Clause)** or hardware VAAPI/QSV/NVENC where available, with `libx264` strictly opt-in if the end-user/buyer supplies their own FFmpeg binary.
  2. Remove hardcoded WinGet GPL path (`BtbN.FFmpeg.GPL`) from `engines/rendering/utils/ffmpeg_base.py:28,44`; use `shutil.which("ffmpeg")` or `FFMPEG_BIN` env var.
  3. In Dockerfiles, install or compile an **LGPLv2.1+ FFmpeg build** (`--disable-gpl`, `--enable-libopenh264`, `--enable-libvpx`, `--enable-libopus`) and document this explicitly in `THIRD_PARTY_NOTICES.md`.

### 4.2 Resolving Hatch (`@hatch/space-sdk`) & Attribution Discrepancies
1. **Hatch Origin Audit:**
   - Founder must download and archive Hatch's official Terms of Service / IP Ownership clause confirming full commercial ownership of exported code.
   - Replace `@hatch/space-sdk` completely with original `@creator-engine/runtime-sdk` (and migrate actions into FastAPI), leaving zero `@hatch/*` imports or references.
2. **Purge External Stock Hotlinks & Dead Attributions:**
   - Remove all `images.unsplash.com` URLs from `projects.py:112` and dashboard components; replace with local procedural SVG/Canvas thumbnails.
   - Rewrite `licenses/ATTRIBUTION.md` -> `THIRD_PARTY_NOTICES.md`: remove unused references (`Fabric.js`, `WaveSurfer.js`, `Motion`, `ClipsAI` if not used), add actual dependencies (`FastAPI`, `SQLAlchemy`, `Drizzle ORM`, `Express`, `Zod`, `React`, `Tailwind CSS`, `Playwright`, `OpenCV`, `OpenH264`, `Google Fonts OFL-1.1`), and explicitly document MIT license election for `jszip@3.10.2` (`MIT OR GPL-3.0-or-later`).
   - Exclude `yt-dlp` and `free_proxy` from `requirements.txt` and Docker images (currently installed in local Python env, unused by Creator Engine).

### 4.3 Establishing Clean-Room Git Provenance & SBOM
1. Initialize a clean standalone `.git` repository (`main` branch), add `.gitignore` excluding `.env`, `storage/`, `*.db`, `*.bin`, `node_modules/`, and commit structured milestones with clean commit messages.
2. Generate machine-readable SBOMs on every CI build (`cyclonedx-py` / `npm sbom` -> `SBOM.cdx.json`) and verify zero GPL/AGPL packages exist in Python/Node dependency trees.
3. Add explicit proprietary copyright/ownership headers and a root `LICENSE` (`PROPRIETARY — All Rights Reserved; Transferable Asset`) + contributor IP assignment ledger.
