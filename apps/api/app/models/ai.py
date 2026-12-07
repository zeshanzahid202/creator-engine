from sqlalchemy import String, Integer, Float, Boolean, ForeignKey, Text, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from datetime import datetime
from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid, utc_now

class ProcessingJob(Base, TimestampMixin):
    __tablename__ = "processing_jobs"
    __table_args__ = (
        Index("idx_jobs_workspace", "workspace_id", "status"),
        Index("idx_jobs_project", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True)
    media_asset_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=True)
    job_type: Mapped[str] = mapped_column(String(64), nullable=False) # MEDIA_PROBE, THUMBNAIL_GENERATION, PROXY_GENERATION, VIDEO_TRIM, ASPECT_RATIO_CONVERSION, PREVIEW_RENDER, FINAL_EXPORT, transcription
    status: Mapped[str] = mapped_column(String(32), default="waiting", nullable=False) # waiting, queued, processing, completed, failed, cancelled
    progress_percentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    current_stage: Mapped[str] = mapped_column(String(128), default="Queued", nullable=False)
    payload_json: Mapped[Optional[str]] = mapped_column(Text, default="{}", nullable=True)
    result_json: Mapped[Optional[str]] = mapped_column(Text, default="{}", nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="jobs")
    attempts: Mapped[List["JobAttempt"]] = relationship("JobAttempt", back_populates="job", cascade="all, delete-orphan")

class JobAttempt(Base):
    __tablename__ = "job_attempts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    job_id: Mapped[str] = mapped_column(String(36), ForeignKey("processing_jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    error_details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    duration_seconds: Mapped[Optional[float]] = mapped_column(Float, default=0.0, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    job: Mapped["ProcessingJob"] = relationship("ProcessingJob", back_populates="attempts")

class Transcript(Base, TimestampMixin):
    __tablename__ = "transcripts"
    __table_args__ = (
        Index("idx_transcripts_media", "media_asset_id"),
        Index("idx_transcripts_workspace", "workspace_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True)
    media_asset_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=True)
    workspace_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=True)
    language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)
    model_size: Mapped[str] = mapped_column(String(32), default="base", nullable=False)
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    full_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="completed", nullable=False)
    processing_time_seconds: Mapped[Optional[float]] = mapped_column(Float, default=0.0, nullable=True)

    segments: Mapped[List["TranscriptSegment"]] = relationship("TranscriptSegment", back_populates="transcript", cascade="all, delete-orphan")

class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"
    __table_args__ = (
        Index("idx_transcript_timing", "transcript_id", "start_time"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    transcript_id: Mapped[str] = mapped_column(String(36), ForeignKey("transcripts.id", ondelete="CASCADE"), nullable=False)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    words_json: Mapped[Optional[str]] = mapped_column(Text, default="[]", nullable=True) # Word level [{word, start, end, confidence}]
    is_user_edited: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    speaker_label: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    transcript: Mapped["Transcript"] = relationship("Transcript", back_populates="segments")

class DetectedScene(Base):
    __tablename__ = "detected_scenes"
    __table_args__ = (
        Index("idx_detected_scenes_media", "media_asset_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    media_asset_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=True)
    scene_index: Mapped[int] = mapped_column(Integer, nullable=False)
    start_frame: Mapped[int] = mapped_column(Integer, nullable=False)
    end_frame: Mapped[int] = mapped_column(Integer, nullable=False)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    cut_type: Mapped[str] = mapped_column(String(32), default="cut", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

class ClipCandidate(Base):
    __tablename__ = "clip_candidates"
    __table_args__ = (
        Index("idx_clip_candidates_media", "media_asset_id"),
        Index("idx_clip_candidates_ws", "workspace_id"),
        Index("idx_clip_candidates_status", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)
    media_asset_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("media_assets.id", ondelete="CASCADE"), nullable=True)
    workspace_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=True)
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    viral_score: Mapped[int] = mapped_column(Integer, default=80, nullable=False) # 0 to 100
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    hook_text: Mapped[str] = mapped_column(Text, nullable=False)
    topic_summary: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    suggested_hashtags: Mapped[Optional[str]] = mapped_column(Text, default="[]", nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending_review", nullable=False) # pending_review, approved, rejected
    preview_path: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    preview_job_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

class Clip(Base, TimestampMixin):
    __tablename__ = "clips"
    __table_args__ = (
        Index("idx_clips_workspace", "workspace_id"),
        Index("idx_clips_project", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_time: Mapped[float] = mapped_column(Float, nullable=False)
    end_time: Mapped[float] = mapped_column(Float, nullable=False)
    duration_seconds: Mapped[float] = mapped_column(Float, nullable=False)
    aspect_ratio: Mapped[str] = mapped_column(String(16), default="9:16", nullable=False)
    viral_score: Mapped[int] = mapped_column(Integer, default=90, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="ready_for_review", nullable=False)
    preview_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    export_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)

    project: Mapped["Project"] = relationship("Project", back_populates="clips")
