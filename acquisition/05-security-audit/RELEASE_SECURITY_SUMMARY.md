# Release Security Audit Summary

Full security evidence: [`docs/SECURITY_HARDENING_REPORT.md`](../../docs/SECURITY_HARDENING_REPORT.md) and [`tests/test_security_matrix.py`](../../tests/test_security_matrix.py).

## Verified Controls
- **Authentication:** Argon2id (`m=65536, t=2, p=2`) + explicit HS256/HS512 JWT validation + persistent `RevokedToken` logout revocation; no dev auth bypasses (`validate_auth_config()` fails closed on weak/placeholder `SECRET_KEY`).
- **Multi-Tenant Isolation:** Workspace role verification (`owner`, `admin`, `editor`, `viewer`, `reviewer`) and cross-tenant `403` enforcement tested across Projects, Media, Clips, Clipping, Brands, Scenes, Writing, Campaigns, Workflows, Batch, Audio, Exports, Notifications, Reviews.
- **Day 7 Hardening Fixes:**
  - Updated `.env.example` & `package.json` `dev:api` from `0.0.0.0` to localhost `127.0.0.1` default.
  - Added origin-checked CORS headers onto FastAPI `RequestValidationError` and global `500` exception handlers (`apps/api/app/main.py`).
- **Dependency Scans:** `npm audit` = `0` vulnerabilities (root & `brand-studio`), `npm ci --offline` in RC package = `0` vulnerabilities, Git history/tree secret scans (`AIza`, `sk-`, `ghp_`, `PRIVATE KEY`) = `0` hits.
