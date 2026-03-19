"""add approval_gates table

Revision ID: 004
Revises: 003
Create Date: 2026-03-19
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    existing = inspector.get_table_names()

    if "approval_gates" not in existing:
        op.create_table(
            "approval_gates",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "session_id",
                sa.String(36),
                sa.ForeignKey("pipeline_sessions.session_id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("phase_name", sa.String(50), nullable=False),
            sa.Column("gate_type", sa.String(20), server_default="phase"),
            sa.Column("status", sa.String(20), server_default="pending"),
            sa.Column("description", sa.String(500), nullable=True),
            sa.Column("context_json", sa.dialects.postgresql.JSONB(), server_default="{}"),
            sa.Column("user_comment", sa.Text(), nullable=True),
            sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
        op.create_index("ix_approval_gates_session_id", "approval_gates", ["session_id"])
        op.create_index("ix_approval_gates_status", "approval_gates", ["status"])


def downgrade() -> None:
    op.drop_index("ix_approval_gates_status", table_name="approval_gates")
    op.drop_index("ix_approval_gates_session_id", table_name="approval_gates")
    op.drop_table("approval_gates")
