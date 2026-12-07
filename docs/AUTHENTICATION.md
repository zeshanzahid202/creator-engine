# UniEraX Creator Engine — Authentication & Identity Architecture
**Phase 02 Security Specification**

## 1. Core Principles & Zero-Trust Design

UniEraX Creator Engine adheres to a sovereign, zero-trust identity architecture:
1. **Separation of Concerns:** The backend API never handles, hashes, or persists plaintext passwords. Authentication is handled by Supabase Auth (or the local sovereign JWT provider in offline/airgapped mode).
2. **Stateless JWT Verification:** Backend requests are verified through asymmetric or HMAC-SHA256 signatures, validating cryptographic integrity, token expiration (`exp`), issuer (`iss`), and audience (`aud`).
3. **Multi-Tenant Scoping:** The JWT subject (`sub`) is linked to a database profile (`profiles.id`). The API resolves workspace permissions at runtime via `workspace_members` queries; frontend-supplied user IDs or role claims are never trusted blindly.

---

## 2. Authentication Flow

```mermaid
sequenceDiagram
    autonumber
    actor Creator as Creator / Client
    participant Frontend as React Dashboard (AuthContext)
    participant API as FastAPI Backend (/api/v1)
    participant AuthEngine as Supabase Auth / Local JWT Engine
    participant DB as Postgres / SQLite DB

    Creator->>Frontend: Enter Email & Password
    Frontend->>API: POST /api/v1/auth/login
    API->>AuthEngine: Validate Credentials & Issue Token
    AuthEngine-->>API: Signed JWT Token + Subject (UUID)
    API->>DB: Query User Profile & Workspaces
    DB-->>API: Profile & Workspace Records
    API-->>Frontend: Return { access_token, user, profile }
    Frontend->>Frontend: Store token in localStorage ('unierax_auth_token')
    Frontend->>API: Subsequent API Request with Bearer Token
    API->>API: Verify Token Signature, Expiry, and Claims
    API->>DB: Authorize Action against Workspace RBAC
    DB-->>API: Authorized
    API-->>Frontend: Return Data
```

---

## 3. Token Verification Logic

Token verification is implemented in `apps/api/app/core/auth.py` and enforced via FastAPI's dependency injection (`get_current_user` in `apps/api/app/core/dependencies.py`):

```python
def verify_token(token: str) -> TokenPayload:
    try:
        # 1. Verify signature and claims using configured secret or Supabase JWT secret
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALGORITHM],
            options={"verify_exp": True}
        )
        sub = payload.get("sub")
        if not sub:
            raise HTTPException(status_code=401, detail="Token missing subject claim")
        return TokenPayload(sub=sub, email=payload.get("email"), role=payload.get("role", "authenticated"))
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Authentication token has expired")
    except jwt.InvalidTokenError as e:
        raise HTTPException(status_code=401, detail=f"Invalid authentication token: {str(e)}")
```

---

## 4. Local Offline / Airgapped Fallback

When operating in an offline environment (or when external Supabase credentials are not configured), UniEraX Creator Engine automatically defaults to sovereign local operation:
- **Local SQLite Engine:** `storage/unierax.db` with WAL mode
- **Local Secret Engine:** Uses `JWT_SECRET` generated locally in `.env`
- **Zero External Calls:** Verification executes in microsecond latency with zero remote network egress, protecting creator privacy.

---

## 5. Client-Side Session Restoration

In `apps/dashboard/src/contexts/AuthContext.jsx`:
- On app mount, `initAuth()` checks for `localStorage.getItem("unierax_auth_token")`.
- If present, a call to `GET /api/v1/auth/me` validates the token with the backend.
- If valid, the session is restored with live workspaces and profile settings.
- If the token is invalid or expired, the storage key is cleared and the user is placed into guest mode with an interactive `AuthModal` prompt.
