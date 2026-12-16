"""
Creator Engine — Social Publishing Calendar & OAuth Account Metadata Models
Stores draft/scheduled posts and OAuth configuration status (without faking external delivery).
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid


class SocialAccount(Base, TimestampMixin):
    __tablename__ = "social_accounts"
    __table_args__ = (
        Index("idx_social_acc_workspace", "workspace_id", "platform"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    platform: Mapped[str] = mapped_column(String(32), nullable=False)  # youtube | facebook | instagram | linkedin | tiktok
    account_handle: Mapped[str] = mapped_column(String(128), nullable=False)
    oauth_configured: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="unconfigured", nullable=False)  # unconfigured | connected | revoked
    scopes_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class PublishingPost(Base, TimestampMixin):
    __tablename__ = "publishing_posts"
    __table_args__ = (
        Index("idx_pub_post_workspace", "workspace_id", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    platform: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    hashtags_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    media_asset_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("media_assets.id", ondelete="SET NULL"), nullable=True)
    aspect_ratio: Mapped[str] = mapped_column(String(16), default="9:16", nullable=False)
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="draft", nullable=False)  # draft | scheduled | blocked_no_oauth | published
    validation_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    external_post_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
