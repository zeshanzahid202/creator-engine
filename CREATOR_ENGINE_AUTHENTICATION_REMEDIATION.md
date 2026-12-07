# CREATOR ENGINE — AUTHENTICATION REMEDIATION REPORT (DAY 3)

**Date:** December 7, 2026  
**Branch:** `dev/acquisition-mvp`  
**Commits:** `1f52097835212da36d1645a0441d98978e2f9b4d` (FastAPI/Dashboard), `d7529d4dd1077db195ca4b5eb7f66db6f8fb9868` (Brand Studio)

---

## 1. Remediated Authentication Vulnerabilities

| Vulnerability | Prior Defect | Day 3 Remediation | Code Location |
| :--- | :--- | :--- | :--- |
| **CRITICAL-01: JWT Signature Bypass** | `verify_jwt_token` inspected `SUPABASE_SERVICE_ROLE_KEY` prefix and fell back to `jwt.decode(..., options={"verify_signature": False})`. | Deleted `verify_signature: False`. Enforced explicit header check (`alg == "HS256"`), required claims `["exp", "sub", "iat", "iss", "aud", "jti"]`, strict issuer/audience checks, and strong 32+ char secret validation. | `apps/api/app/core/auth.py` |
| **CRITICAL-02: Passwordless Login** | `/auth/register` discarded passwords; `/auth/login` skipped password checks and auto-registered unknown emails. | Added `password_hash` and `is_active` on `Profile` (`database/migrations/005_security_auth_hardening.sql`), RFC-9106 **Argon2id** hashing (`cryptography.hazmat.primitives.kdf.argon2.Argon2id`, `m=65536, t=2, p=2`), min 10-char password policy, constant-time verification with timing-equalized dummy check, uniform `"Invalid email or password."` `HTTP 401`, and sliding-window rate limiter (`10/60s`). | `apps/api/app/api/v1/endpoints/auth.py`, `apps/api/app/core/auth.py`, `apps/api/app/schemas/auth.py`, `apps/api/app/models/identity.py` |
| **CRITICAL-03: Default-Open Local Bypass** | `AUTH_ALLOW_LOCAL_DEV_BYPASS` defaulted `true`, auto-returning hardcoded `creator@unierax.io` `owner`; `AuthContext.jsx` fabricated `Muhammad Zeshan` offline `owner` sessions. | Deleted `AUTH_ALLOW_LOCAL_DEV_BYPASS` and `LOCAL_DEV_USER_ID`. Removed implicit `Profile` creation inside `get_current_user`. Stripped hardcoded mock owner fallback from `AuthContext.jsx` so unauthenticated sessions clear tokens and prompt login. | `apps/api/app/core/dependencies.py`, `apps/api/app/config/settings.py`, `apps/dashboard/src/contexts/AuthContext.jsx` |
| **Session Revocation Missing** | `/auth/logout` returned `200` without invalidating tokens. | Added `RevokedToken` table (`revoked_tokens`) keyed by `jti`; `/auth/logout` persists `jti`, and `get_current_user` rejects revoked tokens with `HTTP 401`. | `apps/api/app/models/identity.py`, `apps/api/app/core/dependencies.py` |
| **Hardcoded Fallback Secret** | `SECRET_KEY` defaulted to `"0123456789abcdef0123456789abcdef"` and `API_HOST` defaulted to `"0.0.0.0"`. | Empty `SECRET_KEY` default; `settings.validate_auth_config()` fails startup and token verification if secret `< 32` chars or matches known defaults. `API_HOST` defaults to `"127.0.0.1"`. | `apps/api/app/config/settings.py`, `apps/api/app/main.py` |
| **HIGH-04: Role Substring & Escalation** | `"owner" in user_role` in `check_permission`; `add_workspace_member` allowed admins to assign `"owner"` and auto-created placeholder profiles. | Replaced substring match with exact `ROLE_PERMISSIONS.get(user_role, [])` lookup. Constrained `MemberAddRequest.role` to `Literal["admin", "editor", "reviewer", "viewer"]` and required registered `Profile`. Forced `plan_tier="free"` on workspace creation. | `apps/api/app/core/auth.py`, `apps/api/app/api/v1/endpoints/workspaces.py`, `apps/api/app/schemas/workspace.py` |
| **CRITICAL-04: Brand Studio Self-Asserted `memberId`** | UI rendered `"Acting as"` switcher; `actions.ts` trusted client `memberId`. | Removed `"Acting as"` `<select>` dropdown (`App.tsx`); added mandatory HS256 Bearer JWT verification on `POST /actions` (except scoped review actions) and derived `ctx.actor` exclusively from DB member lookup. | `apps/brand-studio/server/src/server.ts`, `apps/brand-studio/server/src/actions.ts`, `apps/brand-studio/sdk/client.tsx`, `apps/brand-studio/client/src/App.tsx` |

---

## 2. Token Invalidation & Legacy Account Migration Policy

1. **Invalidating Previously Issued Insecure Tokens:** Because `verify_jwt_token` now enforces `options={"require": ["exp", "sub", "iat", "iss", "aud", "jti"]}` alongside mandatory `HS256` signature checks with non-default `SECRET_KEY` (`>=32` chars), **100% of pre-Day-3 tokens** (including legacy unsigned tokens, wrong-secret tokens, and tokens lacking `jti`) fail validation immediately with `HTTP 401`.
2. **Legacy Accounts Without `password_hash`:** Existing rows in copied/legacy SQLite databases have `password_hash = NULL`. Neither `/auth/login` nor any shared default password allows access (`if not profile or not profile.password_hash: raise 401`). Pre-existing accounts require an explicit password-set / reset flow before password login succeeds.
3. **Brand Studio Isolation Status:** Brand Studio authentication now enforces server-verified HS256 JWTs for local/isolated usage, while `apps/brand-studio/` as an application remains **isolated pending Hatch Terms of Service IP clearance** and is slated for clean-room replacement during application unification.
