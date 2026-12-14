from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.auth import security_scheme, verify_jwt_token, AuthenticatedUser, check_permission
from app.models.identity import Profile, Workspace, WorkspaceMember, RevokedToken


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> AuthenticatedUser:
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    payload = verify_jwt_token(credentials.credentials)
    user_id = payload["sub"]
    jti = payload["jti"]

    revoked_stmt = select(RevokedToken.jti).where(RevokedToken.jti == jti)
    if (await db.execute(revoked_stmt)).scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session has been revoked.",
        )

    stmt = select(Profile).where(Profile.id == user_id)
    profile = (await db.execute(stmt)).scalar_one_or_none()
    if not profile or not profile.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication session.",
        )

    return AuthenticatedUser(
        user_id=profile.id,
        email=profile.email,
        jti=jti,
        metadata=payload,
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


async def resolve_workspace_project_id(
    workspace_id: str,
    requested_project_id: Optional[str],
    user_id: str,
    db: AsyncSession,
) -> str:
    """Validate an explicit project_id in the workspace or lazily provision a default project for Exports."""
    import uuid
    from app.models.projects import Project

    if requested_project_id:
        proj = (await db.execute(select(Project).where(Project.id == requested_project_id))).scalar_one_or_none()
        if not proj or proj.workspace_id != workspace_id:
            raise HTTPException(status_code=403, detail="Project does not belong to target workspace.")
        return proj.id

    existing = (
        await db.execute(select(Project).where(Project.workspace_id == workspace_id).limit(1))
    ).scalar_one_or_none()
    if existing:
        return existing.id

    default_proj = Project(
        id=str(uuid.uuid4()),
        workspace_id=workspace_id,
        created_by_id=user_id,
        title="Default Studio Project",
        project_type="editor",
        status="draft",
    )
    db.add(default_proj)
    await db.flush()
    return default_proj.id
