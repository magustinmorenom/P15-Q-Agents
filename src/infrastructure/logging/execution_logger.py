"""ExecutionLogger — structured, persistent flight recorder. Thread-safe."""

from __future__ import annotations

import asyncio
import logging

from src.infrastructure.database.connection import get_session_factory
from src.infrastructure.database.models import PipelineExecutionLog

logger = logging.getLogger(__name__)


class ExecutionLogger:
    """Logs pipeline events to the database. Full content, no truncation.

    Designed to be called from the sync CrewAI thread via run_coroutine_threadsafe.
    """

    def __init__(self, session_id: str, loop: asyncio.AbstractEventLoop):
        self.session_id = session_id
        self.loop = loop

    def _run(self, coro):
        try:
            future = asyncio.run_coroutine_threadsafe(coro, self.loop)
            future.result(timeout=15)
        except Exception:
            logger.debug("ExecutionLogger._run failed", exc_info=True)

    def log(
        self,
        event_type: str,
        phase_name: str | None = None,
        agent_id: str | None = None,
        content: str | None = None,
        metadata: dict | None = None,
    ) -> None:
        """Log an event. Safe to call from any thread."""
        self._run(self._log(event_type, phase_name, agent_id, content, metadata))

    async def _log(
        self,
        event_type: str,
        phase_name: str | None,
        agent_id: str | None,
        content: str | None,
        metadata: dict | None,
    ) -> None:
        factory = get_session_factory()
        async with factory() as db:
            entry = PipelineExecutionLog(
                session_id=self.session_id,
                event_type=event_type,
                phase_name=phase_name,
                agent_id=agent_id,
                content=content,
                metadata_=metadata or {},
            )
            db.add(entry)
            await db.commit()
