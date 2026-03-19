"""add agent_logs table

Revision ID: 002
Revises: 001
Create Date: 2026-03-16
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    existing = inspector.get_table_names()

    if "agent_logs" not in existing:
        op.create_table(
            "agent_logs",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "session_id",
                sa.String(36),
                sa.ForeignKey("pipeline_sessions.session_id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("agent_id", sa.String(10), nullable=False),
            sa.Column("event_type", sa.String(20), nullable=False, server_default="llm_call"),
            sa.Column("prompt_summary", sa.Text(), nullable=True),
            sa.Column("input_tokens", sa.Integer(), server_default="0"),
            sa.Column("output_tokens", sa.Integer(), server_default="0"),
            sa.Column("total_tokens", sa.Integer(), server_default="0"),
            sa.Column("duration_ms", sa.Integer(), server_default="0"),
            sa.Column("model", sa.String(100), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
        op.create_index("ix_agent_logs_session_id", "agent_logs", ["session_id"])
        op.create_index("ix_agent_logs_agent_id", "agent_logs", ["agent_id"])


def downgrade() -> None:
    op.drop_index("ix_agent_logs_agent_id", table_name="agent_logs")
    op.drop_index("ix_agent_logs_session_id", table_name="agent_logs")
    op.drop_table("agent_logs")
