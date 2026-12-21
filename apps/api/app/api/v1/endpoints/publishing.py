"""
Creator Engine — Provider-Independent Social Publishing & Content Calendar (`/api/v1/publishing`)
Evaluates YouTube, Facebook, Instagram, LinkedIn, and TikTok OAuth readiness and enforces
platform-specific validation specs. Strict fail-closed on external publish calls without valid OAuth.
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.models.publishing import PublishingPost, SocialAccount
from app.schemas.common import APIResponse

router = APIRouter()

PLATFORM_SPECS: Dict[str, Dict[str, Any]] = {
    "youtube": {
        "name": "YouTube Data API v3",
        "max_caption_chars": 5000,
        "max_hashtags": 15,
        "recommended_aspects": ["16:9", "9:16"],
        "oauth_env_keys": ["YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET"],
        "scopes": ["https://www.googleapis.com/auth/youtube.upload"],
    },
    "instagram": {
        "name": "Instagram Graph API (Meta)",
        "max_caption_chars": 2200,
        "max_hashtags": 30,
        "recommended_aspects": ["1:1", "4:5", "9:16"],
        "oauth_env_keys": ["META_APP_ID", "META_APP_SECRET"],
        "scopes": ["instagram_basic", "instagram_content_publish"],
    },
    "facebook": {
        "name": "Facebook Pages Graph API (Meta)",
        "max_caption_chars": 63206,
        "max_hashtags": 30,
        "recommended_aspects": ["1:1", "4:5", "16:9", "9:16"],
        "oauth_env_keys": ["META_APP_ID", "META_APP_SECRET"],
        "scopes": ["pages_manage_posts", "pages_read_engagement"],
    },
    "linkedin": {
        "name": "LinkedIn Marketing / UGC API",
        "max_caption_chars": 3000,
        "max_hashtags": 10,
        "recommended_aspects": ["1:1", "16:9", "4:5"],
        "oauth_env_keys": ["LINKEDIN_CLIENT_ID", "LINKEDIN_CLIENT_SECRET"],
        "scopes": ["w_member_social", "w_organization_social"],
    },
    "tiktok": {
        "name": "TikTok Content Posting API",
        "max_caption_chars": 2200,
        "max_hashtags": 10,
        "recommended_aspects": ["9:16"],
        "oauth_env_keys": ["TIKTOK_CLIENT_KEY", "TIKTOK_CLIENT_SECRET"],
        "scopes": ["video.publish"],
    },
}


def _env_oauth_ready(keys: List[str]) -> bool:
    return all(bool(os.getenv(k, "").strip() and not os.getenv(k, "").strip().startswith(("your-", "replace-"))) for k in keys)


def validate_post_for_platform(platform: str, caption: str, hashtags: List[str], aspect_ratio: str) -> Dict[str, Any]:
    spec = PLATFORM_SPECS.get(platform)
    if not spec:
        raise ValueError(f"Unsupported publishing platform '{platform}'.")
    warnings: List[str] = []
    errors: List[str] = []

    if len(caption) > spec["max_caption_chars"]:
        errors.append(f"Caption length ({len(caption)}) exceeds {spec['name']} limit ({spec['max_caption_chars']}).")
    if len(hashtags) > spec["max_hashtags"]:
        warnings.append(f"Hashtag count ({len(hashtags)}) exceeds recommended {spec['max_hashtags']} for {platform}.")
    if aspect_ratio not in spec["recommended_aspects"]:
        warnings.append(
            f"Aspect ratio '{aspect_ratio}' is non-standard for {platform}; recommended: {', '.join(spec['recommended_aspects'])}."
        )

    return {
        "platform": platform,
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "char_count": len(caption),
        "max_caption_chars": spec["max_caption_chars"],
    }


def _serialize_post(p: PublishingPost) -> Dict[str, Any]:
    return {
        "id": p.id,
        "workspace_id": p.workspace_id,
        "project_id": p.project_id,
        "platform": p.platform,
        "title": p.title,
        "caption": p.caption,
        "hashtags": json.loads(p.hashtags_json or "[]"),
        "media_asset_id": p.media_asset_id,
        "aspect_ratio": p.aspect_ratio,
        "scheduled_at": p.scheduled_at.isoformat() if p.scheduled_at else None,
        "status": p.status,
        "validation": json.loads(p.validation_json or "{}"),
        "external_post_url": p.external_post_url,
        "created_at": p.created_at,
    }


class CreatePostRequest(BaseModel):
    workspace_id: str
    project_id: Optional[str] = None
    platform: str = "linkedin"
    title: str = Field(..., min_length=2, max_length=250)
    caption: str = Field(..., min_length=2, max_length=10000)
    hashtags: List[str] = Field(default_factory=list)
    media_asset_id: Optional[str] = None
    aspect_ratio: str = "16:9"
    scheduled_at: Optional[str] = None


@router.get("/providers", response_model=APIResponse[List[Dict[str, Any]]], summary="Inspect Social OAuth Configuration & Platform Validation Specs")
async def list_social_providers(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    rows = (await db.execute(select(SocialAccount).where(SocialAccount.workspace_id == workspace_id))).scalars().all()
    acc_by_plat = {r.platform: r for r in rows}

    out = []
    for plat, spec in PLATFORM_SPECS.items():
        env_ok = _env_oauth_ready(spec["oauth_env_keys"])
        acc = acc_by_plat.get(plat)
        out.append({
            "platform": plat,
            "name": spec["name"],
            "oauth_app_configured": env_ok,
            "account_connected": bool(acc and acc.oauth_configured and acc.status == "connected"),
            "connection_status": acc.status if acc else ("app_ready_needs_user_oauth" if env_ok else "unconfigured"),
            "required_env_vars": spec["oauth_env_keys"],
            "scopes": spec["scopes"],
            "recommended_aspects": spec["recommended_aspects"],
            "max_caption_chars": spec["max_caption_chars"],
        })
    return APIResponse(data=out)


@router.get("/posts", response_model=APIResponse[List[Dict[str, Any]]], summary="List Workspace Publishing Calendar & Drafts")
async def list_publishing_posts(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    rows = (
        await db.execute(select(PublishingPost).where(PublishingPost.workspace_id == workspace_id).order_by(desc(PublishingPost.created_at)))
    ).scalars().all()
    return APIResponse(data=[_serialize_post(r) for r in rows])


@router.post("/posts", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Create Validated Publishing Draft / Calendar Slot")
async def create_publishing_post(
    req: CreatePostRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    try:
        validation = validate_post_for_platform(req.platform, req.caption, req.hashtags, req.aspect_ratio)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    sched_dt: Optional[datetime] = None
    if req.scheduled_at:
        try:
            sched_dt = datetime.fromisoformat(req.scheduled_at.replace("Z", "+00:00"))
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="Invalid ISO scheduled_at timestamp.") from exc

    post = PublishingPost(
        id=str(uuid.uuid4()),
        workspace_id=req.workspace_id,
        project_id=req.project_id,
        platform=req.platform,
        title=req.title.strip(),
        caption=req.caption.strip(),
        hashtags_json=json.dumps(req.hashtags),
        media_asset_id=req.media_asset_id,
        aspect_ratio=req.aspect_ratio,
        scheduled_at=sched_dt,
        status="scheduled" if sched_dt else "draft",
        validation_json=json.dumps(validation),
        created_by_id=user.user_id,
    )
    db.add(post)
    await db.commit()
    await db.refresh(post)
    return APIResponse(data=_serialize_post(post), message="Publishing calendar item saved and validated.")


class UpdatePostRequest(BaseModel):
    platform: Optional[str] = None
    title: Optional[str] = Field(default=None, min_length=2, max_length=255)
    caption: Optional[str] = Field(default=None, min_length=1, max_length=4000)
    hashtags: Optional[List[str]] = None
    media_asset_id: Optional[str] = None
    aspect_ratio: Optional[str] = None
    scheduled_at: Optional[str] = None


@router.patch("/posts/{post_id}", response_model=APIResponse[Dict[str, Any]], summary="Update Publishing Draft / Calendar Slot")
async def update_publishing_post(
    post_id: str,
    req: UpdatePostRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    post = (await db.execute(select(PublishingPost).where(PublishingPost.id == post_id))).scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Publishing post not found.")
    role = await get_user_workspace_role(post.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")

    next_platform = req.platform or post.platform
    next_caption = req.caption.strip() if req.caption is not None else post.caption
    next_tags = req.hashtags if req.hashtags is not None else json.loads(post.hashtags_json or "[]")
    next_aspect = req.aspect_ratio or post.aspect_ratio
    try:
        validation = validate_post_for_platform(next_platform, next_caption, next_tags, next_aspect)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    if req.title is not None:
        post.title = req.title.strip()
    post.platform = next_platform
    post.caption = next_caption
    post.hashtags_json = json.dumps(next_tags)
    post.aspect_ratio = next_aspect
    if req.media_asset_id is not None:
        post.media_asset_id = req.media_asset_id or None
    if req.scheduled_at is not None:
        if req.scheduled_at.strip() == "":
            post.scheduled_at = None
            post.status = "draft"
        else:
            try:
                post.scheduled_at = datetime.fromisoformat(req.scheduled_at.replace("Z", "+00:00"))
                post.status = "scheduled"
            except ValueError as exc:
                raise HTTPException(status_code=422, detail="Invalid ISO scheduled_at timestamp.") from exc
    post.validation_json = json.dumps(validation)
    await db.commit()
    await db.refresh(post)
    return APIResponse(data=_serialize_post(post), message="Publishing post updated and re-validated.")


@router.delete("/posts/{post_id}", response_model=APIResponse[Dict[str, str]], summary="Delete Publishing Draft / Post")
async def delete_publishing_post(
    post_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    post = (await db.execute(select(PublishingPost).where(PublishingPost.id == post_id))).scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Publishing post not found.")
    role = await get_user_workspace_role(post.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions.")
    await db.delete(post)
    await db.commit()
    return APIResponse(data={"deleted_id": post_id}, message="Publishing post deleted.")


@router.post("/posts/{post_id}/publish", response_model=APIResponse[Dict[str, Any]], summary="Attempt Live External Publish (Fail-Closed Unless OAuth Connected)")
async def publish_post_live(
    post_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    post = (await db.execute(select(PublishingPost).where(PublishingPost.id == post_id))).scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Publishing post not found.")
    role = await get_user_workspace_role(post.workspace_id, user, db)
    if role not in ("owner", "admin"):
        raise HTTPException(status_code=403, detail="Only Owners/Admins may trigger external social publishing.")

    spec = PLATFORM_SPECS.get(post.platform, {})
    env_ok = _env_oauth_ready(spec.get("oauth_env_keys", []))
    acc = (
        await db.execute(
            select(SocialAccount).where(
                SocialAccount.workspace_id == post.workspace_id,
                SocialAccount.platform == post.platform,
                SocialAccount.status == "connected",
            )
        )
    ).scalar_one_or_none()

    if not env_ok or not acc or not acc.oauth_configured:
        post.status = "blocked_no_oauth"
        await db.commit()
        raise HTTPException(
            status_code=503,
            detail=(
                f"External publishing to {post.platform} is blocked: OAuth credentials "
                f"({', '.join(spec.get('oauth_env_keys', []))}) are not configured/authorized. "
                "Creator Engine never simulates live social posts."
            ),
        )

    # Even with app config present, explicit external HTTP token exchange is required
    raise HTTPException(
        status_code=503,
        detail=f"OAuth token exchange for {post.platform} requires interactive user consent flow.",
    )


@router.get("/calendar.ics", summary="Download Export-Ready iCalendar (.ics) Schedule")
async def export_publishing_ics(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    rows = (
        await db.execute(select(PublishingPost).where(PublishingPost.workspace_id == workspace_id))
    ).scalars().all()
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Creator Engine//Publishing Calendar//EN"]
    for p in rows:
        dt = (p.scheduled_at or p.created_at or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
        lines.extend([
            "BEGIN:VEVENT",
            f"UID:{p.id}@creatorengine.local",
            f"DTSTAMP:{dt}",
            f"DTSTART:{dt}",
            f"SUMMARY:[{p.platform.upper()}] {p.title}",
            f"DESCRIPTION:{p.caption[:240].replace(chr(10), ' ')}",
            "END:VEVENT",
        ])
    lines.append("END:VCALENDAR")
    return Response(
        content="\r\n".join(lines) + "\r\n",
        media_type="text/calendar",
        headers={"Content-Disposition": 'attachment; filename="publishing_calendar.ics"'},
    )


@router.get("/posts/{post_id}/checklist", response_model=APIResponse[Dict[str, Any]], summary="Export Offline Manual Publishing Checklist")
async def export_manual_checklist(
    post_id: str,
    tz: str = "UTC",
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    row = (await db.execute(select(PublishingPost).where(PublishingPost.id == post_id))).scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Publishing post not found.")
    await get_user_workspace_role(row.workspace_id, user, db)
    spec = PLATFORM_SPECS.get(row.platform, {})
    oauth_ready = _env_oauth_ready(spec.get("oauth_env_keys", []))
    hashtags = json.loads(row.hashtags_json or "[]")
    md = (
        f"# Manual Publishing Checklist — {row.title}\n\n"
        f"- **Platform:** {spec.get('name', row.platform)}\n"
        f"- **Aspect Ratio:** {row.aspect_ratio}\n"
        f"- **Timezone:** {tz}\n"
        f"- **Scheduled At:** {row.scheduled_at.isoformat() if row.scheduled_at else 'Unscheduled Draft'}\n"
        f"- **OAuth Status:** {'Authorized' if oauth_ready else 'Blocked (External OAuth Credentials Not Configured)'}\n\n"
        f"## Caption\n{row.caption}\n\n"
        f"## Hashtags\n{' '.join(hashtags) if hashtags else '(None)'}\n"
    )
    return APIResponse(
        data={
            "post_id": row.id,
            "platform": row.platform,
            "timezone": tz,
            "oauth_ready": oauth_ready,
            "required_scopes": spec.get("scopes", []),
            "checklist_markdown": md,
        }
    )
