"""publishing_and_video_gen

Revision ID: 0004_publishing_and_video_gen
Revises: 0003_workflow_batch_automation
Create Date: 2026-12-16 15:30:00.000000
"""

from alembic import op
import sqlalchemy as sa


revision = "0004_publishing_and_video_gen"
down_revision = "0003_workflow_batch_automation"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "social_accounts",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("platform", sa.String(length=32), nullable=False),
        sa.Column("account_handle", sa.String(length=128), nullable=False),
        sa.Column("oauth_configured", sa.Boolean(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("scopes_json", sa.Text(), nullable=False),
        sa.Column("created_by_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by_id"], ["profiles.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("social_accounts", schema=None) as batch_op:
        batch_op.create_index("idx_social_acc_workspace", ["workspace_id", "platform"], unique=False)

    op.create_table(
        "publishing_posts",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("workspace_id", sa.String(length=36), nullable=False),
        sa.Column("project_id", sa.String(length=36), nullable=True),
        sa.Column("platform", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("caption", sa.Text(), nullable=False),
        sa.Column("hashtags_json", sa.Text(), nullable=False),
        sa.Column("media_asset_id", sa.String(length=36), nullable=True),
        sa.Column("aspect_ratio", sa.String(length=16), nullable=False),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("validation_json", sa.Text(), nullable=False),
        sa.Column("external_post_url", sa.String(length=1024), nullable=True),
        sa.Column("created_by_id", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by_id"], ["profiles.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["media_asset_id"], ["media_assets.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["workspace_id"], ["workspaces.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("publishing_posts", schema=None) as batch_op:
        batch_op.create_index("idx_pub_post_workspace", ["workspace_id", "status"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("publishing_posts", schema=None) as batch_op:
        batch_op.drop_index("idx_pub_post_workspace")
    op.drop_table("publishing_posts")

    with op.batch_alter_table("social_accounts", schema=None) as batch_op:
        batch_op.drop_index("idx_social_acc_workspace")
    op.drop_table("social_accounts")
