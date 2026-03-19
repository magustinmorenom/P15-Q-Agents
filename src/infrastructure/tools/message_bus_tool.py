"""Message bus tool for inter-agent communication."""

import redis
from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field

from src.infrastructure.message_bus.bus import STREAMS
from src.infrastructure.message_bus.events import AgentEvent


class MessageBusPublishInput(BaseModel):
    stream: str = Field(description="Stream channel: agent_state, task_dispatch, task_output, escalation, context_update, alert")
    event_type: str = Field(description="Event type: state_change, task_output, delegation, escalation, alert")
    from_agent: str = Field(description="Source agent ID (e.g., 'agent_001')")
    to_agent: str | None = Field(default=None, description="Target agent ID")
    payload: dict = Field(default_factory=dict, description="Event payload data")


class MessageBusTool(BaseTool):
    name: str = "message_bus"
    description: str = "Publish events to the Redis Streams message bus for inter-agent communication."
    args_schema: type[BaseModel] = MessageBusPublishInput

    def _run(
        self,
        stream: str,
        event_type: str,
        from_agent: str,
        to_agent: str | None = None,
        payload: dict | None = None,
    ) -> str:
        """Publish synchronously — CrewAI calls tools from a ThreadPoolExecutor."""
        try:
            event = AgentEvent(
                event_type=event_type,
                from_agent=from_agent,
                to_agent=to_agent,
                payload=payload or {},
            )
            stream_key = STREAMS.get(stream, f"events:{stream}")
            client = redis.from_url("redis://localhost:6379/0", decode_responses=True)
            try:
                msg_id = client.xadd(stream_key, {"data": event.model_dump_json()})
            finally:
                client.close()
            return f"Published event {event.event_id} to {stream} (msg_id: {msg_id})"
        except Exception as e:
            return f"Error publishing event: {e}"
