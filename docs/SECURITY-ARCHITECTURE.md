# UniEraX Creator Engine — Security & Multi-Tenant Architecture
**Phase 02 Security Specification**

## 1. Multi-Tenant Isolation Strategy

UniEraX Creator Engine is architected to support enterprise multi-tenancy with mathematical guarantees of tenant data segregation:

1. **Foreign Key Anchoring:** All operational tables (`projects`, `media_assets`, `processing_jobs`, `timelines`, `exports`, `usage_events`) are anchored to a specific `workspace_id`.
2. **Cascade Isolation:** Workspace deletion cascades down to all associated projects, timelines, files, and background jobs, preventing orphaned records.
3. **Database-Level Row Level Security (RLS):** In PostgreSQL / Supabase, Row Level Security is enabled on every domain table (`database/migrations/002_rls_policies.sql`). Even if an application-layer bug were to omit a workspace filter, PostgreSQL rejects cross-tenant reads and mutations at the engine level:
   ```sql
   CREATE POLICY projects_tenant_isolation ON projects
       FOR ALL
       USING (
           workspace_id IN (
               SELECT workspace_id FROM workspace_members
               WHERE user_id = auth.uid()
           )
       );
   ```
4. **API-Layer Dependency Verification:** In `apps/api/app/core/dependencies.py`, all endpoints taking a `workspace_id` invoke `require_workspace_permission()` before querying the database, ensuring unauthorized requests fail fast with `HTTP 403 Forbidden` without touching business logic.

---

## 2. Token Security & Cryptographic Integrity

- **Algorithm:** HMAC-SHA256 (`HS256`) or asymmetric `RS256` matching Supabase Auth configurations.
- **Expiry:** Strict token expiration time (`exp` claim, standard 7 days with seamless refresh).
- **Transport Security:** In production, all communications require HTTPS (TLS 1.3) with HSTS headers.
- **Frontend Storage:** Tokens are held in browser storage and transmitted strictly via standard `Authorization: Bearer <token>` headers. Cookies with `HttpOnly; Secure; SameSite=Strict` are supported for SSR configurations.

---

## 3. Cross-Origin Resource Sharing (CORS) Policy

CORS is strictly configured in `apps/api/app/main.py`:
- By default, requests are restricted to approved frontend origins:
  - `http://localhost:3000` (Marketing Website)
  - `http://localhost:3001` (Creator Studio Dashboard)
  - Production SaaS domains configured via `ALLOWED_ORIGINS` in `.env`
- Wildcard `*` origins are strictly forbidden when credentials are enabled.

---

## 4. Rate-Limiting & Abuse Prevention

To protect system resources against denial of service or runaway AI jobs:
- **Health Check & Ping:** 60 requests/minute per IP
- **Authentication Endpoints (`/auth/login`, `/auth/register`):** 10 requests/minute per IP (defends against credential stuffing and brute force)
- **Job Creation Endpoints (`/jobs/`):** 20 requests/minute per workspace (prevents local worker starvation)
- **Request Identification:** Every incoming request receives a unique `X-Request-ID` header tracked through structured logs for audit reconstruction.

---

## 5. Media Copyright & Ethical AI Governance

UniEraX implements proactive compliance guardrails:
1. **Mandatory Rights Affirmation:** `POST /api/v1/media/` enforces `rights_confirmed: true`. Requests with unconfirmed or missing rights are rejected immediately with `HTTP 400 Bad Request`.
2. **Platform AI Disclosure Acknowledgement:** Creators agree during Step 5 of onboarding to follow platform synthetic media labeling rules (YouTube synthetic media label, TikTok AI-generated tag, Meta Photorealistic AI badge).
3. **Local-First Privacy:** Video frames, audio waves, and transcripts are analyzed locally on the creator's machine. Zero media bytes or private customer data are dispatched to third-party proprietary LLMs without explicit user consent.
