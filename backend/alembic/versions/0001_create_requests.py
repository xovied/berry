"""create requests table

Revision ID: 0001_create_requests
Revises:
Create Date: 2026-12-17
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_create_requests"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    request_status = postgresql.ENUM(
        "QUEUED", "PROCESSING", "DONE", "FAILED", name="request_status", create_type=False
    )
    request_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "requests",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", request_status, nullable=False),
        sa.Column("error_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_requests_status_created_at",
        "requests",
        ["status", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_requests_status_created_at", table_name="requests")
    op.drop_table("requests")
    sa.Enum(name="request_status").drop(op.get_bind(), checkfirst=True)
