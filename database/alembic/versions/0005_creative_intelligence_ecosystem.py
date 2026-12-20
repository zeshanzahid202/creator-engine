"""creative_intelligence_ecosystem

Revision ID: 0005_creative_intelligence_ecosystem
Revises: 0004_publishing_and_video_gen
Create Date: 2026-12-19 10:30:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "0005_creative_intelligence_ecosystem"
down_revision = "0004_publishing_and_video_gen"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "creative_genome_profiles",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("brand_kit_id", sa.String(length=36), nullable=True),
        sa.Column("source_project_id", sa.String(length=36), nullable=True),
        sa.Column("name", sa.String(length=160), nullable=False, server_default="Workspace Creative Genome"),
        sa.Column("approved_only", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        sa.Column("source_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("profile_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("last_synthesized_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["brand_kit_id"], ["brand_kits.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["source_project_id"], ["projects.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["created_by_id"], ["profiles.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_genome_workspace", "creative_genome_profiles", ["workspace_id", "brand_kit_id"])

    op.create_table(
        "workflow_definitions",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=True),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("trigger_type", sa.String(length=48), nullable=False, server_default="manual"),
        sa.Column("is_template", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("nodes_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("edges_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("created_by_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["created_by_id"], ["profiles.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_wf_def_workspace", "workflow_definitions", ["workspace_id", "project_id"])

    with op.batch_alter_table("campaigns") as batch_op:
        batch_op.add_column(sa.Column("research_inputs_json", sa.Text(), nullable=False, server_default="{}"))
        batch_op.add_column(sa.Column("content_plan_json", sa.Text(), nullable=False, server_default="[]"))
        batch_op.add_column(sa.Column("stage_trace_json", sa.Text(), nullable=False, server_default="[]"))

    with op.batch_alter_table("campaign_deliverables") as batch_op:
        batch_op.add_column(sa.Column("quality_report_json", sa.Text(), nullable=False, server_default="{}"))
        batch_op.add_column(sa.Column("selected_asset_ids_json", sa.Text(), nullable=False, server_default="[]"))
        batch_op.add_column(sa.Column("media_outputs_json", sa.Text(), nullable=False, server_default="{}"))
        batch_op.add_column(sa.Column("approval_status", sa.String(length=32), nullable=False, server_default="pending"))
        batch_op.add_column(sa.Column("revision_count", sa.Integer(), nullable=False, server_default="1"))

    with op.batch_alter_table("workflow_runs") as batch_op:
        batch_op.add_column(sa.Column("definition_id", sa.String(length=36), nullable=True))
        batch_op.add_column(sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"))
        batch_op.add_column(sa.Column("max_retries", sa.Integer(), nullable=False, server_default="2"))
        batch_op.add_column(sa.Column("resumed_from_step", sa.String(length=128), nullable=True))
        batch_op.add_column(sa.Column("graph_snapshot_json", sa.Text(), nullable=False, server_default="{}"))
        batch_op.add_column(sa.Column("notifications_json", sa.Text(), nullable=False, server_default="[]"))

    with op.batch_alter_table("batch_items") as batch_op:
        batch_op.add_column(sa.Column("campaign_mode", sa.String(length=48), nullable=False, server_default="catalog"))
        batch_op.add_column(sa.Column("target_locale", sa.String(length=24), nullable=True))
        batch_op.add_column(sa.Column("target_format", sa.String(length=48), nullable=True))
        batch_op.add_column(sa.Column("approval_status", sa.String(length=32), nullable=False, server_default="pending"))
        batch_op.add_column(sa.Column("preview_json", sa.Text(), nullable=False, server_default="{}"))


def downgrade() -> None:
    with op.batch_alter_table("batch_items") as batch_op:
        batch_op.drop_column("preview_json")
        batch_op.drop_column("approval_status")
        batch_op.drop_column("target_format")
        batch_op.drop_column("target_locale")
        batch_op.drop_column("campaign_mode")

    with op.batch_alter_table("workflow_runs") as batch_op:
        batch_op.drop_column("notifications_json")
        batch_op.drop_column("graph_snapshot_json")
        batch_op.drop_column("resumed_from_step")
        batch_op.drop_column("max_retries")
        batch_op.drop_column("retry_count")
        batch_op.drop_column("definition_id")

    with op.batch_alter_table("campaign_deliverables") as batch_op:
        batch_op.drop_column("revision_count")
        batch_op.drop_column("approval_status")
        batch_op.drop_column("media_outputs_json")
        batch_op.drop_column("selected_asset_ids_json")
        batch_op.drop_column("quality_report_json")

    with op.batch_alter_table("campaigns") as batch_op:
        batch_op.drop_column("stage_trace_json")
        batch_op.drop_column("content_plan_json")
        batch_op.drop_column("research_inputs_json")

    op.drop_index("idx_wf_def_workspace", table_name="workflow_definitions")
    op.drop_table("workflow_definitions")
    op.drop_index("idx_genome_workspace", table_name="creative_genome_profiles")
    op.drop_table("creative_genome_profiles")
