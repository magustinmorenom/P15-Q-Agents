"""add pipeline sessions and chat messages

Revision ID: 001
Revises:
Create Date: 2026-03-16
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    existing = inspector.get_table_names()

    if "pipeline_sessions" not in existing:
        op.create_table(
            "pipeline_sessions",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("session_id", sa.String(36), unique=True, nullable=False),
            sa.Column("project_name", sa.String(200), nullable=False),
            sa.Column("root_folder", sa.Text(), nullable=False),
            sa.Column("permissions", postgresql.JSONB(), server_default="{}"),
            sa.Column("status", sa.String(20), nullable=False, server_default="setup"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        )

    if "chat_messages" not in existing:
        op.create_table(
            "chat_messages",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "session_id",
                sa.String(36),
                sa.ForeignKey("pipeline_sessions.session_id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("role", sa.String(10), nullable=False),
            sa.Column("agent_id", sa.String(10), nullable=True),
            sa.Column("content", sa.Text(), nullable=False),
            sa.Column("attachment_filename", sa.String(255), nullable=True),
            sa.Column("attachment_content", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
        op.create_index("ix_chat_messages_session_id", "chat_messages", ["session_id"])


def downgrade() -> None:
    op.drop_index("ix_chat_messages_session_id", table_name="chat_messages")
    op.drop_table("chat_messages")
    op.drop_table("pipeline_sessions")
