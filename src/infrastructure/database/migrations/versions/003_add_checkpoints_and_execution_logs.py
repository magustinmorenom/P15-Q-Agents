"""add pipeline_checkpoints, pipeline_execution_logs, alter pipeline_sessions

Revision ID: 003
Revises: 002
Create Date: 2026-03-19
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    existing = inspector.get_table_names()

    # --- pipeline_checkpoints ---
    if "pipeline_checkpoints" not in existing:
        op.create_table(
            "pipeline_checkpoints",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "session_id",
                sa.String(36),
                sa.ForeignKey("pipeline_sessions.session_id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("phase_name", sa.String(50), nullable=False),
            sa.Column("crew_index", sa.Integer(), server_default="0"),
            sa.Column("flow_state_json", sa.dialects.postgresql.JSONB(), nullable=False),
            sa.Column("crew_outputs_json", sa.dialects.postgresql.JSONB(), server_default="{}"),
            sa.Column("status", sa.String(20), server_default="in_progress"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
        op.create_index("ix_pipeline_checkpoints_session_id", "pipeline_checkpoints", ["session_id"])

    # --- pipeline_execution_logs ---
    if "pipeline_execution_logs" not in existing:
        op.create_table(
            "pipeline_execution_logs",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "session_id",
                sa.String(36),
                sa.ForeignKey("pipeline_sessions.session_id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("event_type", sa.String(30), nullable=False),
            sa.Column("phase_name", sa.String(50), nullable=True),
            sa.Column("agent_id", sa.String(10), nullable=True),
            sa.Column("content", sa.Text(), nullable=True),
            sa.Column("metadata_", sa.dialects.postgresql.JSONB(), server_default="{}"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
        op.create_index("ix_pipeline_execution_logs_session_id", "pipeline_execution_logs", ["session_id"])
        op.create_index("ix_pipeline_execution_logs_event_type", "pipeline_execution_logs", ["event_type"])

    # --- alter pipeline_sessions: add pipeline_mode, current_phase, last_checkpoint_id ---
    existing_cols = [c["name"] for c in inspector.get_columns("pipeline_sessions")]

    if "pipeline_mode" not in existing_cols:
        op.add_column("pipeline_sessions", sa.Column("pipeline_mode", sa.String(20), server_default="normal"))

    if "current_phase" not in existing_cols:
        op.add_column("pipeline_sessions", sa.Column("current_phase", sa.String(50), nullable=True))

    if "last_checkpoint_id" not in existing_cols:
        op.add_column("pipeline_sessions", sa.Column("last_checkpoint_id", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("pipeline_sessions", "last_checkpoint_id")
    op.drop_column("pipeline_sessions", "current_phase")
    op.drop_column("pipeline_sessions", "pipeline_mode")

    op.drop_index("ix_pipeline_execution_logs_event_type", table_name="pipeline_execution_logs")
    op.drop_index("ix_pipeline_execution_logs_session_id", table_name="pipeline_execution_logs")
    op.drop_table("pipeline_execution_logs")

    op.drop_index("ix_pipeline_checkpoints_session_id", table_name="pipeline_checkpoints")
    op.drop_table("pipeline_checkpoints")
