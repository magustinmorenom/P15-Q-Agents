"""Event types for the message bus."""

import uuid
from datetime import datetime, timezone

from pydantic import BaseModel, Field


class AgentEvent(BaseModel):
    """Base event for all inter-agent communication."""

    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    event_type: str  # state_change, task_output, delegation, escalation, alert, etc.
    from_agent: str
    to_agent: str | None = None
    payload: dict = Field(default_factory=dict)


class StateChangeEvent(AgentEvent):
    event_type: str = "state_change"
    # payload: {"status": "ACTIVE", "task": "..."}


class TaskDispatchEvent(AgentEvent):
    event_type: str = "task_dispatch"
    # payload: {"task_id": "...", "task_type": "...", "priority": 1}


class TaskOutputEvent(AgentEvent):
    event_type: str = "task_output"
    # payload: {"task_id": "...", "result": {...}, "artifacts": [...]}


class EscalationEvent(AgentEvent):
    event_type: str = "escalation"
    # payload: {"reason": "...", "severity": "CRITICAL", "context": {...}}


class ContextUpdateEvent(AgentEvent):
    event_type: str = "context_update"
    # payload: {"doc_id": "...", "action": "create|update|delete"}


class AlertEvent(AgentEvent):
    event_type: str = "alert"
    # payload: {"level": "WARNING", "title": "...", "description": "..."}
