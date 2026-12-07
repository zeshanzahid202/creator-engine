import base64
import hmac
import os
import secrets
import jwt
from typing import Optional, Dict, Any
from datetime import datetime, timezone
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id
from cryptography.exceptions import InvalidKey
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer
from app.config.settings import settings
from app.core.logging import logger

security_scheme = HTTPBearer(auto_error=False)

_ARGON2_MEMORY_COST = 65536
_ARGON2_ITERATIONS = 2
_ARGON2_LANES = 2
_ARGON2_LENGTH = 32
_DUMMY_SALT = b"0123456789abcdef"

ROLE_PERMISSIONS = {
    "owner": [
        "workspace:delete",
        "workspace:billing",
        "workspace:manage_roles",
        "workspace:manage_members",
        "project:delete",
        "project:write",
        "project:read",
        "media:upload",
        "job:create",
        "clip:approve",
    ],
    "admin": [
        "workspace:manage_members",
        "project:delete",
        "project:write",
        "project:read",
        "media:upload",
        "job:create",
        "clip:approve",
    ],
    "editor": ["project:write", "project:read", "media:upload", "job:create"],
    "reviewer": ["project:read", "clip:approve"],
    "viewer": ["project:read"],
}


class AuthenticatedUser:
    def __init__(
        self,
        user_id: str,
        email: str,
        role: str = "viewer",
        jti: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.user_id = user_id
        self.email = email
        self.role = role
        self.jti = jti
        self.metadata = metadata or {}


def hash_password(password: str) -> str:
    """Hash a password using RFC-9106 Argon2id."""
    salt = secrets.token_bytes(16)
    kdf = Argon2id(
        salt=salt,
        length=_ARGON2_LENGTH,
        iterations=_ARGON2_ITERATIONS,
        lanes=_ARGON2_LANES,
        memory_cost=_ARGON2_MEMORY_COST,
    )
    digest = kdf.derive(password.encode("utf-8"))
    salt_b64 = base64.b64encode(salt).decode("ascii")
    hash_b64 = base64.b64encode(digest).decode("ascii")
    return f"$argon2id$v=19$m={_ARGON2_MEMORY_COST},t={_ARGON2_ITERATIONS},p={_ARGON2_LANES}${salt_b64}${hash_b64}"


def verify_password(password: str, stored_hash: Optional[str]) -> bool:
    """Verify an Argon2id password hash in constant time."""
    if not stored_hash or not stored_hash.startswith("$argon2id$"):
        return False
    try:
        parts = stored_hash.split("$")
        if len(parts) != 6:
            return False
        params = dict(item.split("=") for item in parts[3].split(","))
        m_cost = int(params["m"])
        t_cost = int(params["t"])
        p_cost = int(params["p"])
        salt = base64.b64decode(parts[4].encode("ascii"))
        expected = base64.b64decode(parts[5].encode("ascii"))
        kdf = Argon2id(
            salt=salt,
            length=len(expected),
            iterations=t_cost,
            lanes=p_cost,
            memory_cost=m_cost,
        )
        kdf.verify(password.encode("utf-8"), expected)
        return True
    except (ValueError, KeyError, InvalidKey):
        return False


def dummy_password_verify(password: str) -> None:
    """Equalize timing when email does not exist or has no password set."""
    kdf = Argon2id(
        salt=_DUMMY_SALT,
        length=_ARGON2_LENGTH,
        iterations=_ARGON2_ITERATIONS,
        lanes=_ARGON2_LANES,
        memory_cost=_ARGON2_MEMORY_COST,
    )
    kdf.derive(password.encode("utf-8"))


def verify_jwt_token(token: str) -> Dict[str, Any]:
    """Strictly verifies HS256 JWT signature, expiry, issuer, audience, and required claims."""
    try:
        secret = settings.validate_auth_config()
    except RuntimeError as e:
        logger.error("Auth secret configuration error: %s", str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication service is not configured.",
        )

    try:
        header = jwt.get_unverified_header(token)
        if header.get("alg") != "HS256":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token.",
            )

        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            audience=settings.AUTH_AUDIENCE,
            issuer=settings.AUTH_ISSUER,
            options={"require": ["exp", "sub", "iat", "iss", "aud", "jti"]},
        )
        if not payload.get("sub") or not payload.get("jti"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token.",
            )
        return payload
    except HTTPException:
        raise
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired.",
        )
    except jwt.PyJWTError:
        logger.warning("JWT verification failed.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
        )


def check_permission(user_role: str, required_permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(user_role, [])
    return required_permission in perms
