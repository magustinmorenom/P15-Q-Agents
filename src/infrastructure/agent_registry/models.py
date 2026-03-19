"""Agent registry models."""

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class AgentStatus(StrEnum):
    ACTIVE = "ACTIVE"
    IDLE = "IDLE"
    WAITING = "WAITING"
    ERROR = "ERROR"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"


class AgentRecord(BaseModel):
    """Runtime state of an agent."""

    agent_id: str
    agent_name: str
    layer: str
    status: AgentStatus = AgentStatus.IDLE
    current_task: str | None = None
    started_at: datetime | None = None
    last_heartbeat: datetime | None = None
    error_count: int = 0
    tasks_completed: int = 0
    metadata: dict = Field(default_factory=dict)
