from sqlalchemy import String, Integer, BigInteger, Float, Boolean, ForeignKey, Text, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from datetime import datetime
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid, utc_now

class Timeline(Base, TimestampMixin):
    __tablename__ = "timelines"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    fps: Mapped[int] = mapped_column(Integer, default=60, nullable=False)

    revisions: Mapped[List["TimelineRevision"]] = relationship("TimelineRevision", back_populates="timeline", cascade="all, delete-orphan")

class TimelineRevision(Base):
    __tablename__ = "timeline_revisions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    timeline_id: Mapped[str] = mapped_column(String(36), ForeignKey("timelines.id", ondelete="CASCADE"), nullable=False, index=True)
    revision_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    tracks_state_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    timeline: Mapped["Timeline"] = relationship("Timeline", back_populates="revisions")

class CaptionTrack(Base, TimestampMixin):
    __tablename__ = "caption_tracks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    style_name: Mapped[str] = mapped_column(String(64), default="viral_karaoke", nullable=False)
    font_family: Mapped[str] = mapped_column(String(64), default="Space Grotesk", nullable=False)
    font_size: Mapped[int] = mapped_column(Integer, default=28, nullable=False)
    highlight_color: Mapped[str] = mapped_column(String(16), default="#FACC15", nullable=False)
    animation_type: Mapped[str] = mapped_column(String(32), default="bounce", nullable=False)

    segments: Mapped[List["CaptionSegment"]] = relationship("CaptionSegment", back_populates="track", cascade="all, delete-orphan")

class CaptionSegment(Base):
    __tablename__ = "caption_segments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    caption_track_id: Mapped[str] = mapped_column(String(36), ForeignKey("caption_tracks.id", ondelete="CASCADE"), nullable=False, index=True)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    words_json: Mapped[Optional[str]] = mapped_column(Text, default="[]", nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    track: Mapped["CaptionTrack"] = relationship("CaptionTrack", back_populates="segments")

class RenderJob(Base, TimestampMixin):
    __tablename__ = "render_jobs"
    __table_args__ = (
        Index("idx_render_workspace", "workspace_id"),
        Index("idx_render_project", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    output_format: Mapped[str] = mapped_column(String(16), default="mp4", nullable=False)
    resolution: Mapped[str] = mapped_column(String(32), default="1080x1920", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="queued", nullable=False) # queued, rendering, completed, failed
    progress_percentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    output_file_path: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

class Export(Base):
    __tablename__ = "exports"
    __table_args__ = (
        Index("idx_export_workspace", "workspace_id"),
        Index("idx_export_project", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    target_platform: Mapped[str] = mapped_column(String(64), default="tiktok", nullable=False)
    download_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
