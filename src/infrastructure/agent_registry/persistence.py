"""Database persistence for agent registry."""

from datetime import datetime, timezone

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.agent_registry.models import AgentRecord, AgentStatus
from src.infrastructure.database.models import AgentState


async def load_all_agents(session: AsyncSession) -> list[AgentRecord]:
    """Load all agent records from database."""
    result = await session.execute(select(AgentState))
    rows = result.scalars().all()
    return [
        AgentRecord(
            agent_id=row.agent_id,
            agent_name=row.agent_name,
            layer=row.layer,
            status=AgentStatus(row.status),
            current_task=row.current_task,
            started_at=row.started_at,
            last_heartbeat=row.last_heartbeat,
            error_count=row.error_count,
            tasks_completed=row.tasks_completed,
            metadata=row.metadata_ or {},
        )
        for row in rows
    ]


async def persist_agent_state(session: AsyncSession, record: AgentRecord) -> None:
    """Persist agent state to database."""
    await session.execute(
        update(AgentState)
        .where(AgentState.agent_id == record.agent_id)
        .values(
            status=record.status,
            current_task=record.current_task,
            started_at=record.started_at,
            last_heartbeat=record.last_heartbeat or datetime.now(timezone.utc),
            error_count=record.error_count,
            tasks_completed=record.tasks_completed,
            metadata=record.metadata,
        )
    )
    await session.commit()
