from typing import Optional
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.auth import security_scheme, verify_jwt_token, AuthenticatedUser, check_permission
from app.config.settings import settings
from app.models.identity import Profile, Workspace, WorkspaceMember

LOCAL_DEV_USER_ID = "00000000-0000-0000-0000-000000000001"
LOCAL_DEV_USER_EMAIL = "creator@unierax.io"

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db)
) -> AuthenticatedUser:
    # 1. Bearer token present
    if credentials:
        payload = verify_jwt_token(credentials.credentials)
        user_id = payload.get("sub") or payload.get("user_id") or LOCAL_DEV_USER_ID
        email = payload.get("email") or LOCAL_DEV_USER_EMAIL

        # Ensure Profile exists in database
        stmt = select(Profile).where(Profile.id == user_id)
        res = await db.execute(stmt)
        profile = res.scalar_one_or_none()
        if not profile:
            profile = Profile(
                id=user_id,
                email=email,
                full_name=payload.get("user_metadata", {}).get("full_name", "Creator User"),
                onboarding_completed=True
            )
            db.add(profile)
            await db.commit()

        return AuthenticatedUser(user_id=user_id, email=email, metadata=payload)

    # 2. Local dev bypass if enabled
    if settings.AUTH_ALLOW_LOCAL_DEV_BYPASS:
        stmt = select(Profile).where(Profile.id == LOCAL_DEV_USER_ID)
        res = await db.execute(stmt)
        profile = res.scalar_one_or_none()
        if not profile:
            profile = Profile(
                id=LOCAL_DEV_USER_ID,
                email=LOCAL_DEV_USER_EMAIL,
                full_name="Zeshan Zahid (Lead Creator)",
                creator_type="YouTuber",
                onboarding_completed=True
            )
            db.add(profile)
            await db.commit()

        return AuthenticatedUser(
            user_id=LOCAL_DEV_USER_ID,
            email=LOCAL_DEV_USER_EMAIL,
            role="owner"
        )

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing Authorization header."
    )

async def get_user_workspace_role(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> str:
    """
    Verifies that the authenticated user is an active member of workspace_id.
    Prevents cross-workspace data leakage.
    """
    # Check if user is workspace owner directly
    ws_stmt = select(Workspace).where(Workspace.id == workspace_id)
    ws_res = await db.execute(ws_stmt)
    workspace = ws_res.scalar_one_or_none()

    if not workspace:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found.")

    if workspace.owner_id == user.user_id:
        return "owner"

    # Check member table
    stmt = select(WorkspaceMember).where(
        WorkspaceMember.workspace_id == workspace_id,
        WorkspaceMember.user_id == user.user_id
    )
    res = await db.execute(stmt)
    member = res.scalar_one_or_none()

    if not member:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden: You are not a member of this workspace."
        )

    return member.role

def require_workspace_permission(required_permission: str):
    async def permission_checker(
        workspace_id: str,
        role: str = Depends(get_user_workspace_role)
    ):
        if not check_permission(role, required_permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required: {required_permission}"
            )
        return role
    return permission_checker
