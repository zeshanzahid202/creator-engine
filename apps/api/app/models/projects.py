from sqlalchemy import String, Integer, BigInteger, Float, Boolean, ForeignKey, Text, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid

class Project(Base, TimestampMixin):
    __tablename__ = "projects"
    __table_args__ = (
        Index("idx_project_workspace", "workspace_id", "status"),
        Index("idx_project_created_at", "created_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    created_by_id: Mapped[str] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    project_type: Mapped[str] = mapped_column(String(64), default="clipping", nullable=False) # clipping, editor, captions, reframe, thumbnail
    status: Mapped[str] = mapped_column(String(32), default="draft", nullable=False) # draft, processing, ready_for_review, completed, failed, archived
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    duration_seconds: Mapped[Optional[float]] = mapped_column(Float, default=0.0, nullable=False)
    clips_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    workspace: Mapped["Workspace"] = relationship("Workspace", back_populates="projects")
    settings: Mapped[Optional["ProjectSetting"]] = relationship("ProjectSetting", back_populates="project", uselist=False, cascade="all, delete-orphan")
    media_assets: Mapped[List["MediaAsset"]] = relationship("MediaAsset", back_populates="project")
    jobs: Mapped[List["ProcessingJob"]] = relationship("ProcessingJob", back_populates="project", cascade="all, delete-orphan")
    clips: Mapped[List["Clip"]] = relationship("Clip", back_populates="project", cascade="all, delete-orphan")

class ProjectSetting(Base, TimestampMixin):
    __tablename__ = "project_settings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), unique=True, nullable=False)
    target_aspect_ratio: Mapped[str] = mapped_column(String(16), default="9:16", nullable=False)
    target_platform: Mapped[str] = mapped_column(String(64), default="tiktok", nullable=False)
    preferred_clip_length: Mapped[str] = mapped_column(String(32), default="30-60s", nullable=False)
    caption_style: Mapped[str] = mapped_column(String(64), default="viral_karaoke", nullable=False)
    color_preset: Mapped[str] = mapped_column(String(64), default="cinematic", nullable=False)
    audio_normalized: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    ai_speaker_tracking: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    project: Mapped["Project"] = relationship("Project", back_populates="settings")

class MediaFolder(Base, TimestampMixin):
    __tablename__ = "media_folders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    parent_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("media_folders.id", ondelete="SET NULL"), nullable=True)

    assets: Mapped[List["MediaAsset"]] = relationship("MediaAsset", back_populates="folder")

class MediaAsset(Base, TimestampMixin):
    __tablename__ = "media_assets"
    __table_args__ = (
        Index("idx_media_workspace", "workspace_id"),
        Index("idx_media_project", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    folder_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("media_folders.id", ondelete="SET NULL"), nullable=True)
    uploaded_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)

    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(128), default="video/mp4", nullable=False)
    duration_seconds: Mapped[Optional[float]] = mapped_column(Float, default=0.0, nullable=True)
    width: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    height: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    codec: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    fps: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    aspect_ratio: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    thumbnail_path: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    proxy_path: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="ready", nullable=False)
    rights_confirmed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="media_assets")
    folder: Mapped[Optional["MediaFolder"]] = relationship("MediaFolder", back_populates="assets")
