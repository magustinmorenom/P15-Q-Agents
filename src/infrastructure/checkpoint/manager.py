"""CheckpointManager — persists and restores pipeline state between crashes."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone

from sqlalchemy import select, update

from src.infrastructure.database.connection import get_session_factory
from src.infrastructure.database.models import PipelineCheckpoint, PipelineSession

logger = logging.getLogger(__name__)


class CheckpointManager:
    """Persists and restores pipeline state between crashes.

    Runs in the sync CrewAI thread; uses run_coroutine_threadsafe to reach the DB.
    """

    def __init__(self, session_id: str, loop: asyncio.AbstractEventLoop):
        self.session_id = session_id
        self.loop = loop

    def _run(self, coro):
        future = asyncio.run_coroutine_threadsafe(coro, self.loop)
        return future.result(timeout=30)

    # ── Save ─────────────────────────────────────────────────────────────

    def save_checkpoint(
        self,
        phase_name: str,
        crew_index: int,
        flow_state_dict: dict,
        crew_outputs: dict | None = None,
        status: str = "in_progress",
    ) -> int:
        """Save a checkpoint after a crew completes. Returns checkpoint id."""
        return self._run(self._save_checkpoint(
            phase_name, crew_index, flow_state_dict, crew_outputs or {}, status,
        ))

    async def _save_checkpoint(
        self, phase_name: str, crew_index: int,
        flow_state_dict: dict, crew_outputs: dict, status: str,
    ) -> int:
        factory = get_session_factory()
        async with factory() as db:
            cp = PipelineCheckpoint(
                session_id=self.session_id,
                phase_name=phase_name,
                crew_index=crew_index,
                flow_state_json=flow_state_dict,
                crew_outputs_json=crew_outputs,
                status=status,
            )
            db.add(cp)
            await db.commit()
            await db.refresh(cp)

            # Update session with last checkpoint
            await db.execute(
                update(PipelineSession)
                .where(PipelineSession.session_id == self.session_id)
                .values(
                    last_checkpoint_id=cp.id,
                    current_phase=phase_name,
                )
            )
            await db.commit()
            logger.info(
                "Checkpoint saved: session=%s phase=%s crew=%d status=%s id=%d",
                self.session_id, phase_name, crew_index, status, cp.id,
            )
            return cp.id

    def save_phase_complete(self, phase_name: str, flow_state_dict: dict) -> int:
        """Mark phase as completed in checkpoint."""
        return self.save_checkpoint(phase_name, -1, flow_state_dict, status="completed")

    # ── Restore ──────────────────────────────────────────────────────────

    def get_last_checkpoint(self, skip_failed: bool = False) -> PipelineCheckpoint | None:
        return self._run(self._get_last_checkpoint(skip_failed))

    async def _get_last_checkpoint(self, skip_failed: bool = False) -> PipelineCheckpoint | None:
        factory = get_session_factory()
        async with factory() as db:
            query = (
                select(PipelineCheckpoint)
                .where(PipelineCheckpoint.session_id == self.session_id)
            )
            if skip_failed:
                query = query.where(
                    PipelineCheckpoint.status.in_(["in_progress", "completed"])
                )
            query = query.order_by(PipelineCheckpoint.id.desc()).limit(1)
            result = await db.execute(query)
            return result.scalar_one_or_none()

    def get_resume_point(self) -> tuple[str, int] | None:
        """Return (phase_name, crew_index) to resume from, or None for fresh start.

        Skips 'failed' crash checkpoints — uses last good crew-level checkpoint.
        """
        cp = self.get_last_checkpoint(skip_failed=True)
        if not cp:
            return None
        if cp.status == "completed":
            # Phase was completed — resume from NEXT phase
            return (cp.phase_name, -1)
        # Was in-progress — resume from after this crew
        return (cp.phase_name, cp.crew_index)

    def get_flow_state_dict(self) -> dict | None:
        """Return the serialized FlowState from the last checkpoint."""
        cp = self.get_last_checkpoint()
        if not cp:
            return None
        return cp.flow_state_json
