"""WebSocket event types for the dashboard."""

from pydantic import BaseModel


class WSEvent(BaseModel):
    type: str
    data: dict


class AgentUpdateEvent(WSEvent):
    type: str = "agent_update"
    # data: {"agent_id": "...", "status": "...", "task": "...", "heartbeat": "..."}


class AlertWSEvent(WSEvent):
    type: str = "alert"
    # data: {"level": "...", "agent_id": "...", "title": "...", "description": "..."}


class MessageTraceWSEvent(WSEvent):
    type: str = "message_trace"
    # data: {"from": "...", "to": "...", "type": "...", "summary": "..."}


class PipelineStatusEvent(WSEvent):
    type: str = "pipeline_status"
    # data: {"active_agents": [...], "pending_tasks": N, "completed_tasks": N}


class PipelineChatEvent(WSEvent):
    type: str = "pipeline_chat"
    # data: {"session_id": "...", "message": {id, role, agent_id, content, ...}}
