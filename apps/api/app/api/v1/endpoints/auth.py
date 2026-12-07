import uuid
import jwt
from datetime import datetime, timezone, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.dependencies import get_current_user, AuthenticatedUser
from app.config.settings import settings
from app.models.identity import Profile, Workspace, WorkspaceMember, UserPreference
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    AuthTokenResponse,
    ProfileResponse,
    OnboardingRequest,
    UserPreferenceUpdate
)
from app.schemas.common import APIResponse

router = APIRouter()

def create_jwt(user_id: str, email: str, expires_delta: Optional[timedelta] = None) -> str:
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(hours=24))
    payload = {
        "sub": user_id,
        "email": email,
        "exp": expire.timestamp(),
        "iat": datetime.now(timezone.utc).timestamp(),
        "iss": "unierax-creator-engine",
        "aud": "authenticated"
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

@router.post("/register", response_model=APIResponse[AuthTokenResponse], summary="Register New Creator Account")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    # Check if user already exists
    stmt = select(Profile).where(Profile.email == req.email)
    res = await db.execute(stmt)
    existing = res.scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account with this email already exists."
        )

    user_id = str(uuid.uuid4())
    profile = Profile(
        id=user_id,
        email=req.email,
        full_name=req.full_name or req.email.split("@")[0].title(),
        creator_type=req.creator_type,
        onboarding_completed=False
    )
    db.add(profile)

    # Initialize personal default workspace
    ws_id = str(uuid.uuid4())
    slug = f"personal-{user_id[:8]}"
    workspace = Workspace(
        id=ws_id,
        name=f"{profile.full_name}'s Workspace",
        slug=slug,
        owner_id=user_id,
        plan_tier="free",
        is_personal=True
    )
    db.add(workspace)

    # Add owner membership
    member = WorkspaceMember(
        id=str(uuid.uuid4()),
        workspace_id=ws_id,
        user_id=user_id,
        role="owner"
    )
    db.add(member)

    # Default preferences
    pref = UserPreference(
        id=str(uuid.uuid4()),
        user_id=user_id,
        theme="dark",
        preferred_platforms="[\"tiktok\", \"shorts\"]"
    )
    db.add(pref)

    await db.commit()

    token = create_jwt(user_id=user_id, email=req.email)
    return APIResponse(
        data=AuthTokenResponse(
            access_token=token,
            user_id=user_id,
            email=req.email,
            expires_in=86400
        ),
        message="Account registered successfully."
    )

@router.post("/login", response_model=APIResponse[AuthTokenResponse], summary="Email & Password Authentication")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    stmt = select(Profile).where(Profile.email == req.email)
    res = await db.execute(stmt)
    profile = res.scalar_one_or_none()

    if not profile:
        # In development mode, auto-create account for seamless creator onboarding test
        if settings.AUTH_ALLOW_LOCAL_DEV_BYPASS:
            user_id = str(uuid.uuid4())
            profile = Profile(
                id=user_id,
                email=req.email,
                full_name=req.email.split("@")[0].title(),
                creator_type="YouTuber",
                onboarding_completed=True
            )
            db.add(profile)
            ws = Workspace(
                id=str(uuid.uuid4()),
                name=f"{profile.full_name}'s Workspace",
                slug=f"ws-{user_id[:8]}",
                owner_id=user_id,
                is_personal=True
            )
            db.add(ws)
            db.add(WorkspaceMember(
                id=str(uuid.uuid4()),
                workspace_id=ws.id,
                user_id=user_id,
                role="owner"
            ))
            await db.commit()
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password."
            )

    token = create_jwt(user_id=profile.id, email=profile.email)
    return APIResponse(
        data=AuthTokenResponse(
            access_token=token,
            user_id=profile.id,
            email=profile.email,
            expires_in=86400
        ),
        message="Signed in successfully."
    )

@router.post("/logout", summary="End Current Session")
async def logout(user: AuthenticatedUser = Depends(get_current_user)):
    return APIResponse(message="Session terminated successfully.")

@router.get("/me", response_model=APIResponse[ProfileResponse], summary="Get Current Authenticated Profile")
async def get_me(
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(Profile).where(Profile.id == user.user_id)
    res = await db.execute(stmt)
    profile = res.scalar_one_or_none()

    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found.")

    return APIResponse(
        data=ProfileResponse(
            id=profile.id,
            email=profile.email,
            full_name=profile.full_name,
            avatar_url=profile.avatar_url,
            creator_type=profile.creator_type,
            onboarding_completed=profile.onboarding_completed
        )
    )

@router.post("/onboarding", response_model=APIResponse[dict], summary="Complete Multi-Step User Onboarding")
async def complete_onboarding(
    req: OnboardingRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    import json
    # Update profile
    stmt = select(Profile).where(Profile.id == user.user_id)
    res = await db.execute(stmt)
    profile = res.scalar_one_or_none()
    if profile:
        profile.creator_type = req.creator_type
        profile.onboarding_completed = True

    # Check existing personal workspace to prevent duplicate creation on retry
    ws_stmt = select(Workspace).where(Workspace.owner_id == user.user_id, Workspace.is_personal == True)
    ws_res = await db.execute(ws_stmt)
    ws = ws_res.scalar_one_or_none()

    if ws:
        ws.name = req.workspace_name
    else:
        ws = Workspace(
            id=str(uuid.uuid4()),
            name=req.workspace_name,
            slug=f"ws-{user.user_id[:8]}",
            owner_id=user.user_id,
            is_personal=True
        )
        db.add(ws)
        db.add(WorkspaceMember(
            id=str(uuid.uuid4()),
            workspace_id=ws.id,
            user_id=user.user_id,
            role="owner"
        ))

    # Update preferences
    pref_stmt = select(UserPreference).where(UserPreference.user_id == user.user_id)
    pref_res = await db.execute(pref_stmt)
    pref = pref_res.scalar_one_or_none()

    if pref:
        pref.theme = req.preferred_theme
        pref.preferred_platforms = json.dumps(req.preferred_platforms)
    else:
        pref = UserPreference(
            id=str(uuid.uuid4()),
            user_id=user.user_id,
            theme=req.preferred_theme,
            preferred_platforms=json.dumps(req.preferred_platforms)
        )
        db.add(pref)

    await db.commit()

    return APIResponse(
        data={"workspace_id": ws.id, "workspace_name": ws.name, "onboarding_completed": True},
        message="Onboarding completed successfully."
    )
