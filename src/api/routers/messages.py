"""Message trace endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.connection import get_session
from src.infrastructure.database.models import MessageTrace

router = APIRouter()


@router.get("/")
async def list_messages(
    limit: int = Query(default=50, le=200),
    from_agent: str | None = None,
    to_agent: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    """List recent message traces between agents."""
    query = select(MessageTrace).order_by(MessageTrace.timestamp.desc()).limit(limit)

    if from_agent:
        query = query.where(MessageTrace.from_agent == from_agent)
    if to_agent:
        query = query.where(MessageTrace.to_agent == to_agent)

    result = await session.execute(query)
    messages = result.scalars().all()

    return [
        {
            "trace_id": m.trace_id,
            "timestamp": m.timestamp,
            "from_agent": m.from_agent,
            "to_agent": m.to_agent,
            "message_type": m.message_type,
            "summary": m.summary,
            "status": m.status,
        }
        for m in messages
    ]
