"""
Creator Engine — Unified Clean-Room Creative Production ORM Models
Backs BrandDNA versions, SceneGraph compositions & revisions, CopyDocuments,
Campaign deliverables, and hashed-token review workflows.
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, generate_uuid, utc_now


class BrandDNAVersion(Base, TimestampMixin):
    __tablename__ = "brand_dna_versions"
    __table_args__ = (
        Index("idx_brand_dna_workspace", "workspace_id", "brand_kit_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    brand_kit_id: Mapped[str] = mapped_column(String(36), ForeignKey("brand_kits.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    brand_name: Mapped[str] = mapped_column(String(255), nullable=False)
    dna_json: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class SceneDocument(Base, TimestampMixin):
    __tablename__ = "scene_documents"
    __table_args__ = (
        Index("idx_scene_workspace", "workspace_id", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    brand_version_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("brand_dna_versions.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    kind: Mapped[str] = mapped_column(String(32), default="graphic", nullable=False)
    current_version_no: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    scene_json: Mapped[str] = mapped_column(Text, nullable=False)
    quality_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class SceneRevision(Base):
    __tablename__ = "scene_revisions"
    __table_args__ = (
        Index("idx_scene_rev_scene", "scene_id", "version_no"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    scene_id: Mapped[str] = mapped_column(String(36), ForeignKey("scene_documents.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    scene_json: Mapped[str] = mapped_column(Text, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    change_summary: Mapped[str] = mapped_column(String(255), default="Saved snapshot", nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class CopyDocument(Base, TimestampMixin):
    __tablename__ = "copy_documents"
    __table_args__ = (
        Index("idx_copy_workspace", "workspace_id", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    brand_version_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("brand_dna_versions.id", ondelete="SET NULL"), nullable=True)
    doc_type: Mapped[str] = mapped_column(String(64), default="social_caption", nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    hooks_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    hashtags_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    compliance_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    generation_mode: Mapped[str] = mapped_column(String(64), default="deterministic_rule_engine", nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class Campaign(Base, TimestampMixin):
    __tablename__ = "campaigns"
    __table_args__ = (
        Index("idx_campaign_workspace", "workspace_id", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    brand_version_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("brand_dna_versions.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    offer: Mapped[str] = mapped_column(Text, nullable=False)
    audience: Mapped[str] = mapped_column(String(255), nullable=False)
    channels_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    research_inputs_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    content_plan_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    stage_trace_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="generated", nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class CampaignDeliverable(Base, TimestampMixin):
    __tablename__ = "campaign_deliverables"
    __table_args__ = (
        Index("idx_deliv_campaign", "campaign_id"),
        Index("idx_deliv_workspace", "workspace_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    campaign_id: Mapped[str] = mapped_column(String(36), ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    channel: Mapped[str] = mapped_column(String(64), nullable=False)
    aspect_ratio: Mapped[str] = mapped_column(String(16), nullable=False)
    safe_zone_preset: Mapped[str] = mapped_column(String(64), nullable=False)
    scene_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("scene_documents.id", ondelete="SET NULL"), nullable=True)
    copy_document_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("copy_documents.id", ondelete="SET NULL"), nullable=True)
    headline: Mapped[str] = mapped_column(String(255), nullable=False)
    caption: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[str] = mapped_column(String(128), nullable=False)
    quality_score: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    quality_passed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    quality_report_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    selected_asset_ids_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    media_outputs_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    approval_status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    revision_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="ready", nullable=False)


class ReviewRequest(Base, TimestampMixin):
    __tablename__ = "review_requests"
    __table_args__ = (
        Index("idx_review_workspace", "workspace_id"),
        Index("idx_review_token_hash", "token_hash"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    scene_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("scene_documents.id", ondelete="SET NULL"), nullable=True)
    campaign_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("campaigns.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    token_prefix: Mapped[str] = mapped_column(String(16), nullable=False)
    decision: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    decided_by_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    decided_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class ReviewComment(Base):
    __tablename__ = "review_comments"
    __table_args__ = (
        Index("idx_review_comment_review", "review_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    review_id: Mapped[str] = mapped_column(String(36), ForeignKey("review_requests.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    author_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
    author_name: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class WorkflowRun(Base, TimestampMixin):
    __tablename__ = "workflow_runs"
    __table_args__ = (
        Index("idx_workflow_workspace", "workspace_id", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    brand_version_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("brand_dna_versions.id", ondelete="SET NULL"), nullable=True)
    definition_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    campaign_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    brief_json: Mapped[str] = mapped_column(Text, nullable=False)
    steps_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    output_scene_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("scene_documents.id", ondelete="SET NULL"), nullable=True)
    quality_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    zip_export_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("exports.id", ondelete="SET NULL"), nullable=True)
    cancel_requested: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_retries: Mapped[int] = mapped_column(Integer, default=2, nullable=False)
    resumed_from_step: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    graph_snapshot_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    notifications_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class BatchJob(Base, TimestampMixin):
    __tablename__ = "batch_jobs"
    __table_args__ = (
        Index("idx_batch_job_workspace", "workspace_id", "status"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    brand_version_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("brand_dna_versions.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    template_id: Mapped[str] = mapped_column(String(128), default="tpl_product_launch", nullable=False)
    aspect_ratio: Mapped[str] = mapped_column(String(16), default="1:1", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    total_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    succeeded_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_items: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    zip_export_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("exports.id", ondelete="SET NULL"), nullable=True)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class BatchItem(Base, TimestampMixin):
    __tablename__ = "batch_items"
    __table_args__ = (
        Index("idx_batch_item_job", "batch_job_id", "row_index"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    batch_job_id: Mapped[str] = mapped_column(String(36), ForeignKey("batch_jobs.id", ondelete="CASCADE"), nullable=False)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    row_index: Mapped[int] = mapped_column(Integer, nullable=False)
    slug: Mapped[str] = mapped_column(String(128), nullable=False)
    aspect_ratio: Mapped[str] = mapped_column(String(16), default="1:1", nullable=False)
    campaign_mode: Mapped[str] = mapped_column(String(48), default="catalog", nullable=False)
    target_locale: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)
    target_format: Mapped[Optional[str]] = mapped_column(String(48), nullable=True)
    approval_status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    preview_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    input_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending", nullable=False)
    quality_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    blocking_violations: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    svg_export_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("exports.id", ondelete="SET NULL"), nullable=True)
    png_export_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("exports.id", ondelete="SET NULL"), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class CreativeGenomeProfile(Base, TimestampMixin):
    __tablename__ = "creative_genome_profiles"
    __table_args__ = (
        Index("idx_genome_workspace", "workspace_id", "brand_kit_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    brand_kit_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("brand_kits.id", ondelete="SET NULL"), nullable=True)
    source_project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(160), default="Workspace Creative Genome", nullable=False)
    approved_only: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    source_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    profile_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    last_synthesized_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)


class WorkflowDefinition(Base, TimestampMixin):
    __tablename__ = "workflow_definitions"
    __table_args__ = (
        Index("idx_wf_def_workspace", "workspace_id", "project_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    workspace_id: Mapped[str] = mapped_column(String(36), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False)
    project_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    trigger_type: Mapped[str] = mapped_column(String(48), default="manual", nullable=False)
    is_template: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    nodes_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    edges_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    created_by_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("profiles.id", ondelete="SET NULL"), nullable=True)
