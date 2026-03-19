"""Pydantic response schemas for agents."""

from datetime import datetime

from pydantic import BaseModel


class AgentResponse(BaseModel):
    agent_id: str
    agent_name: str
    layer: str
    status: str
    current_task: str | None = None
    started_at: datetime | None = None
    last_heartbeat: datetime | None = None
    error_count: int = 0
    tasks_completed: int = 0

    model_config = {"from_attributes": True}
