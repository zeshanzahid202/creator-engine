import jwt
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from fastapi import HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.config.settings import settings
from app.core.logging import logger

security_scheme = HTTPBearer(auto_error=False)

ROLE_PERMISSIONS = {
    "owner": ["workspace:delete", "workspace:billing", "workspace:manage_roles", "project:delete", "project:write", "project:read", "clip:approve"],
    "admin": ["workspace:manage_members", "project:delete", "project:write", "project:read", "clip:approve"],
    "editor": ["project:write", "project:read", "media:upload", "job:create"],
    "reviewer": ["project:read", "clip:approve"],
    "viewer": ["project:read"]
}

class AuthenticatedUser:
    def __init__(self, user_id: str, email: str, role: str = "viewer", metadata: Optional[Dict[str, Any]] = None):
        self.user_id = user_id
        self.email = email
        self.role = role
        self.metadata = metadata or {}

def verify_jwt_token(token: str) -> Dict[str, Any]:
    """
    Verifies JWT token. Supports Supabase JWT secret / public key,
    or local dev token verification when operating in local verified mode.
    """
    try:
        # Check if remote Supabase secret is configured
        if settings.SUPABASE_SERVICE_ROLE_KEY and not settings.SUPABASE_SERVICE_ROLE_KEY.startswith("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"):
            # Decode using Supabase JWT secret
            payload = jwt.decode(
                token,
                settings.SUPABASE_SERVICE_ROLE_KEY,
                algorithms=["HS256"],
                options={"verify_exp": True}
            )
            return payload

        # Fallback / Local Dev verification
        unverified = jwt.decode(token, options={"verify_signature": False})
        exp = unverified.get("exp")
        if exp and datetime.fromtimestamp(exp, timezone.utc) < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication token has expired."
            )
        return unverified

    except jwt.PyJWTError as e:
        logger.warning(f"JWT verification failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication token: {str(e)}"
        )

def check_permission(user_role: str, required_permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(user_role, [])
    return required_permission in perms or "owner" in user_role
