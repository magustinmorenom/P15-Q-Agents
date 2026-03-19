"""Agent state endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.schemas.agent import AgentResponse
from src.infrastructure.database.connection import get_session
from src.infrastructure.database.models import AgentState

router = APIRouter()


@router.get("/", response_model=list[AgentResponse])
async def list_agents(session: AsyncSession = Depends(get_session)):
    """List all 27 agents with their current state."""
    result = await session.execute(select(AgentState).order_by(AgentState.agent_id))
    agents = result.scalars().all()
    return [AgentResponse.model_validate(a, from_attributes=True) for a in agents]


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: str, session: AsyncSession = Depends(get_session)):
    """Get a specific agent's state."""
    result = await session.execute(
        select(AgentState).where(AgentState.agent_id == agent_id)
    )
    agent = result.scalar_one_or_none()
    if agent is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
    return AgentResponse.model_validate(agent, from_attributes=True)


@router.get("/{agent_id}/state")
async def get_agent_state(agent_id: str, session: AsyncSession = Depends(get_session)):
    """Get just the status of a specific agent."""
    result = await session.execute(
        select(AgentState.status, AgentState.current_task, AgentState.last_heartbeat)
        .where(AgentState.agent_id == agent_id)
    )
    row = result.one_or_none()
    if row is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
    return {"agent_id": agent_id, "status": row[0], "current_task": row[1], "last_heartbeat": row[2]}
