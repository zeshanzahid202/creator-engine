"""
Creator Engine — Creative Review & Approval Endpoints (`/api/v1/reviews`)
Stores SHA-256 hashed review tokens (never plaintext) and enforces workspace isolation + post-decision locking.
"""

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_workspace_role
from app.models.creative import Campaign, ReviewComment, ReviewRequest, SceneDocument
from app.schemas.common import APIResponse

router = APIRouter()


class ReviewCreateRequest(BaseModel):
    workspace_id: str
    title: str = Field(..., min_length=2, max_length=255)
    scene_id: Optional[str] = None
    campaign_id: Optional[str] = None
    expires_hours: int = Field(default=72, ge=1, le=720)


class ReviewCommentRequest(BaseModel):
    body: str = Field(..., min_length=1, max_length=2000)
    anchor_x: Optional[float] = None
    anchor_y: Optional[float] = None
    timecode_sec: Optional[float] = None


class ReviewDecisionRequest(BaseModel):
    decision: Literal["approved", "changes_requested", "rejected"]
    expected_version_no: Optional[int] = None


_WORKSPACE_EVENTS: Dict[str, List[Dict[str, Any]]] = {}
_EVENT_SEQ = 0


def _emit_ws_event(workspace_id: str, event_type: str, actor: str, payload: Dict[str, Any]) -> Dict[str, Any]:
    global _EVENT_SEQ
    _EVENT_SEQ += 1
    ev = {
        "event_id": _EVENT_SEQ,
        "workspace_id": workspace_id,
        "type": event_type,
        "actor": actor,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }
    buf = _WORKSPACE_EVENTS.setdefault(workspace_id, [])
    buf.append(ev)
    if len(buf) > 200:
        del buf[:-200]
    return ev


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _serialize_review(r: ReviewRequest, comments: List[ReviewComment]) -> Dict[str, Any]:
    return {
        "id": r.id,
        "workspace_id": r.workspace_id,
        "scene_id": r.scene_id,
        "campaign_id": r.campaign_id,
        "title": r.title,
        "token_prefix": r.token_prefix,
        "decision": r.decision,
        "decided_by_name": r.decided_by_name,
        "decided_at": r.decided_at,
        "expires_at": r.expires_at,
        "comments": [
            {
                "id": c.id,
                "author_name": c.author_name,
                "body": c.body,
                "created_at": c.created_at,
            }
            for c in comments
        ],
        "created_at": r.created_at,
    }


@router.get("/", response_model=APIResponse[List[Dict[str, Any]]], summary="List Workspace Review Requests (Masked Tokens)")
async def list_reviews(
    workspace_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    rows = (
        await db.execute(
            select(ReviewRequest)
            .where(ReviewRequest.workspace_id == workspace_id)
            .order_by(desc(ReviewRequest.created_at))
        )
    ).scalars().all()
    comments = (
        await db.execute(select(ReviewComment).where(ReviewComment.workspace_id == workspace_id))
    ).scalars().all()
    by_rev: Dict[str, List[ReviewComment]] = {}
    for c in comments:
        by_rev.setdefault(c.review_id, []).append(c)
    return APIResponse(data=[_serialize_review(r, by_rev.get(r.id, [])) for r in rows])


@router.post("/", response_model=APIResponse[Dict[str, Any]], status_code=status.HTTP_201_CREATED, summary="Create Hashed Review Request")
async def create_review(
    req: ReviewCreateRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    role = await get_user_workspace_role(req.workspace_id, user, db)
    if role not in ("owner", "admin", "editor"):
        raise HTTPException(status_code=403, detail="Insufficient permissions to create reviews.")

    if req.scene_id:
        scn = (await db.execute(select(SceneDocument).where(SceneDocument.id == req.scene_id))).scalar_one_or_none()
        if not scn or scn.workspace_id != req.workspace_id:
            raise HTTPException(status_code=404, detail="Scene not found in workspace.")
    if req.campaign_id:
        cmp = (await db.execute(select(Campaign).where(Campaign.id == req.campaign_id))).scalar_one_or_none()
        if not cmp or cmp.workspace_id != req.workspace_id:
            raise HTTPException(status_code=404, detail="Campaign not found in workspace.")

    raw_token = f"rev_{secrets.token_urlsafe(24)}"
    rev = ReviewRequest(
        id=str(uuid.uuid4()),
        workspace_id=req.workspace_id,
        scene_id=req.scene_id,
        campaign_id=req.campaign_id,
        title=req.title.strip(),
        token_hash=_hash_token(raw_token),
        token_prefix=f"{raw_token[:10]}...",
        expires_at=datetime.now(timezone.utc) + timedelta(hours=req.expires_hours),
        created_by_id=user.user_id,
    )
    db.add(rev)
    await db.commit()
    await db.refresh(rev)
    payload = _serialize_review(rev, [])
    payload["share_token_once"] = raw_token
    return APIResponse(data=payload, message="Created expiring review link (token hashed at rest).")


@router.post("/{review_id}/comments", response_model=APIResponse[Dict[str, Any]], summary="Add Review Comment")
async def add_review_comment(
    review_id: str,
    req: ReviewCommentRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rev = (await db.execute(select(ReviewRequest).where(ReviewRequest.id == review_id))).scalar_one_or_none()
    if not rev:
        raise HTTPException(status_code=404, detail="Review not found.")
    await get_user_workspace_role(rev.workspace_id, user, db)
    if rev.decision is not None:
        raise HTTPException(status_code=409, detail="Review is already finalized and locked against new comments.")

    prefix_anchor = ""
    if req.anchor_x is not None and req.anchor_y is not None:
        prefix_anchor += f"[@({req.anchor_x:.0f},{req.anchor_y:.0f})] "
    if req.timecode_sec is not None:
        prefix_anchor += f"[t={req.timecode_sec:.2f}s] "

    cmt = ReviewComment(
        id=str(uuid.uuid4()),
        review_id=rev.id,
        workspace_id=rev.workspace_id,
        author_id=user.user_id,
        author_name=user.email,
        body=f"{prefix_anchor}{req.body.strip()}",
    )
    db.add(cmt)
    await db.commit()
    await db.refresh(cmt)
    _emit_ws_event(rev.workspace_id, "comment_added", user.email, {"review_id": rev.id, "comment_id": cmt.id, "body": cmt.body})
    return APIResponse(
        data={
            "id": cmt.id,
            "author_name": cmt.author_name,
            "body": cmt.body,
            "created_at": cmt.created_at,
        },
        message="Comment recorded.",
    )


@router.post("/{review_id}/decide", response_model=APIResponse[Dict[str, Any]], summary="Approve or Request Changes")
async def submit_review_decision(
    review_id: str,
    req: ReviewDecisionRequest,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rev = (await db.execute(select(ReviewRequest).where(ReviewRequest.id == review_id))).scalar_one_or_none()
    if not rev:
        raise HTTPException(status_code=404, detail="Review not found.")
    role = await get_user_workspace_role(rev.workspace_id, user, db)
    if role not in ("owner", "admin", "reviewer"):
        raise HTTPException(status_code=403, detail="Only owners, admins, or reviewers may finalize decisions.")

    if rev.scene_id and req.expected_version_no is not None:
        scn = (await db.execute(select(SceneDocument).where(SceneDocument.id == rev.scene_id))).scalar_one_or_none()
        if scn and scn.current_version_no != req.expected_version_no:
            raise HTTPException(
                status_code=409,
                detail=f"Stale approval blocked: scene updated to v{scn.current_version_no}, expected v{req.expected_version_no}.",
            )

    rev.decision = req.decision
    rev.decided_by_name = user.email
    rev.decided_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(rev)
    comments = (await db.execute(select(ReviewComment).where(ReviewComment.review_id == rev.id))).scalars().all()
    _emit_ws_event(rev.workspace_id, "decision_submitted", user.email, {"review_id": rev.id, "decision": rev.decision})
    return APIResponse(data=_serialize_review(rev, comments), message=f"Review marked '{req.decision}'.")


@router.get("/events", response_model=APIResponse[List[Dict[str, Any]]], summary="Authenticated Workspace Collaboration Event Stream")
async def list_review_events(
    workspace_id: str,
    since_id: int = 0,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await get_user_workspace_role(workspace_id, user, db)
    events = [ev for ev in _WORKSPACE_EVENTS.get(workspace_id, []) if ev["event_id"] > since_id]
    return APIResponse(data=events)


@router.get("/{review_id}/manifest", response_model=APIResponse[Dict[str, Any]], summary="Export Version-Bound Review Audit Manifest")
async def export_review_manifest(
    review_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    rev = (await db.execute(select(ReviewRequest).where(ReviewRequest.id == review_id))).scalar_one_or_none()
    if not rev:
        raise HTTPException(status_code=404, detail="Review not found.")
    await get_user_workspace_role(rev.workspace_id, user, db)
    comments = (await db.execute(select(ReviewComment).where(ReviewComment.review_id == rev.id))).scalars().all()
    scene_version = None
    if rev.scene_id:
        scn = (await db.execute(select(SceneDocument).where(SceneDocument.id == rev.scene_id))).scalar_one_or_none()
        if scn:
            scene_version = scn.current_version_no
    return APIResponse(
        data={
            "review": _serialize_review(rev, comments),
            "bound_scene_version": scene_version,
            "workspace_events": [e for e in _WORKSPACE_EVENTS.get(rev.workspace_id, []) if e["payload"].get("review_id") == rev.id],
        }
    )
