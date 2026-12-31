import time
import uuid
import jwt
from collections import defaultdict, deque
from datetime import datetime, timezone, timedelta
from typing import Deque, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.auth import AuthenticatedUser, hash_password, verify_password, dummy_password_verify
from app.core.dependencies import get_current_user
from app.config.settings import settings
from app.models.identity import Profile, Workspace, WorkspaceMember, UserPreference, RevokedToken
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

_AUTH_ATTEMPTS: Dict[str, Deque[float]] = defaultdict(deque)


def _enforce_auth_rate_limit(request: Request, email: str) -> None:
    """Sliding-window 60s rate limit per client IP and normalized email (bounded memory)."""
    limit = max(1, settings.AUTH_RATE_LIMIT_PER_MINUTE)
    now = time.monotonic()
    client_ip = request.client.host if request.client else "unknown"
    key = f"{client_ip}:{email.strip().lower()}"
    if len(_AUTH_ATTEMPTS) > 5000 and key not in _AUTH_ATTEMPTS:
        stale = [k for k, dq in _AUTH_ATTEMPTS.items() if not dq or (now - dq[-1]) > 60.0]
        for sk in stale[:1000]:
            _AUTH_ATTEMPTS.pop(sk, None)
    bucket = _AUTH_ATTEMPTS[key]
    while bucket and (now - bucket[0]) > 60.0:
        bucket.popleft()
    if len(bucket) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many authentication attempts. Please try again later.",
        )
    bucket.append(now)


def create_jwt(user_id: str, email: str, expires_delta: Optional[timedelta] = None) -> str:
    secret = settings.validate_auth_config()
    now = datetime.now(timezone.utc)
    delta = expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = now + delta
    payload = {
        "sub": user_id,
        "email": email,
        "jti": str(uuid.uuid4()),
        "exp": int(expire.timestamp()),
        "iat": int(now.timestamp()),
        "iss": settings.AUTH_ISSUER,
        "aud": settings.AUTH_AUDIENCE,
    }
    return jwt.encode(payload, secret, algorithm="HS256")


@router.post("/register", response_model=APIResponse[AuthTokenResponse], summary="Register New Creator Account")
async def register(req: RegisterRequest, request: Request, db: AsyncSession = Depends(get_db)):
    import os
    env_flag = os.getenv("ALLOW_PUBLIC_REGISTRATION")
    registration_enabled = (
        env_flag.lower() in ("true", "1")
        if env_flag is not None
        else settings.ALLOW_PUBLIC_REGISTRATION
    )
    if not registration_enabled:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Public self-registration is disabled. Provision an operator locally using scripts/create_operator.py.",
        )

    normalized_email = req.email.strip().lower()
    _enforce_auth_rate_limit(request, normalized_email)

    stmt = select(Profile).where(Profile.email == normalized_email)
    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to register with provided credentials.",
        )

    user_id = str(uuid.uuid4())
    profile = Profile(
        id=user_id,
        email=normalized_email,
        password_hash=hash_password(req.password),
        is_active=True,
        full_name=req.full_name or normalized_email.split("@")[0].title(),
        creator_type=req.creator_type,
        onboarding_completed=False,
    )
    db.add(profile)

    ws_id = str(uuid.uuid4())
    slug = f"personal-{user_id[:8]}"
    workspace = Workspace(
        id=ws_id,
        name=f"{profile.full_name}'s Workspace",
        slug=slug,
        owner_id=user_id,
        plan_tier="free",
        is_personal=True,
    )
    db.add(workspace)

    db.add(WorkspaceMember(
        id=str(uuid.uuid4()),
        workspace_id=ws_id,
        user_id=user_id,
        role="owner",
    ))

    db.add(UserPreference(
        id=str(uuid.uuid4()),
        user_id=user_id,
        theme="dark",
        preferred_platforms='["tiktok", "shorts"]',
    ))

    await db.commit()

    token = create_jwt(user_id=user_id, email=normalized_email)
    return APIResponse(
        data=AuthTokenResponse(
            access_token=token,
            user_id=user_id,
            email=normalized_email,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
        message="Account registered successfully.",
    )


@router.post("/login", response_model=APIResponse[AuthTokenResponse], summary="Email & Password Authentication")
async def login(req: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    normalized_email = req.email.strip().lower()
    _enforce_auth_rate_limit(request, normalized_email)

    stmt = select(Profile).where(Profile.email == normalized_email)
    profile = (await db.execute(stmt)).scalar_one_or_none()

    if not profile or not profile.password_hash or not profile.is_active:
        dummy_password_verify(req.password)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not verify_password(req.password, profile.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = create_jwt(user_id=profile.id, email=profile.email)
    return APIResponse(
        data=AuthTokenResponse(
            access_token=token,
            user_id=profile.id,
            email=profile.email,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
        message="Signed in successfully.",
    )


@router.post("/logout", summary="End Current Session")
async def logout(
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if user.jti:
        exp_ts = user.metadata.get("exp")
        expires_at = (
            datetime.fromtimestamp(float(exp_ts), tz=timezone.utc)
            if exp_ts
            else datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        existing = (await db.execute(select(RevokedToken).where(RevokedToken.jti == user.jti))).scalar_one_or_none()
        if not existing:
            db.add(RevokedToken(jti=user.jti, user_id=user.user_id, expires_at=expires_at))
            await db.commit()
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
