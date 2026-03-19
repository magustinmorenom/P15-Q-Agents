"""Redis Streams message bus for inter-agent communication."""

import json
from datetime import datetime, timezone

import redis.asyncio as redis

from src.infrastructure.message_bus.events import AgentEvent

# Stream channels
STREAMS = {
    "agent_state": "events:agent_state",
    "task_dispatch": "events:task_dispatch",
    "task_output": "events:task_output",
    "escalation": "events:escalation",
    "context_update": "events:context_update",
    "alert": "events:alert",
}


class MessageBus:
    """Redis Streams-based message bus for inter-agent communication."""

    def __init__(self, redis_url: str = "redis://localhost:6379/0"):
        self._redis_url = redis_url
        self._client: redis.Redis | None = None

    async def connect(self) -> None:
        self._client = redis.from_url(self._redis_url, decode_responses=True)
        await self._client.ping()

    async def disconnect(self) -> None:
        if self._client:
            await self._client.aclose()

    @property
    def client(self) -> redis.Redis:
        if self._client is None:
            raise RuntimeError("MessageBus not connected. Call connect() first.")
        return self._client

    async def publish(self, stream: str, event: AgentEvent) -> str:
        """Publish an event to a Redis Stream. Returns message ID."""
        stream_key = STREAMS.get(stream, f"events:{stream}")
        data = {"data": event.model_dump_json()}
        msg_id = await self.client.xadd(stream_key, data)
        return msg_id

    async def subscribe(
        self,
        streams: list[str],
        consumer_group: str,
        consumer_name: str,
        count: int = 10,
        block_ms: int = 5000,
    ) -> list[AgentEvent]:
        """Read events from streams using consumer groups."""
        stream_keys = {STREAMS.get(s, f"events:{s}"): ">" for s in streams}

        # Ensure consumer groups exist
        for stream_key in stream_keys:
            try:
                await self.client.xgroup_create(
                    stream_key, consumer_group, id="0", mkstream=True
                )
            except redis.ResponseError:
                pass  # Group already exists

        results = await self.client.xreadgroup(
            consumer_group, consumer_name, stream_keys, count=count, block=block_ms
        )

        events = []
        for _stream_key, messages in results:
            for msg_id, data in messages:
                event = AgentEvent.model_validate_json(data["data"])
                events.append(event)
                # ACK the message
                await self.client.xack(
                    _stream_key, consumer_group, msg_id
                )

        return events

    async def publish_state_change(
        self, agent_id: str, new_status: str, task: str | None = None
    ) -> str:
        """Convenience: publish agent state change."""
        event = AgentEvent(
            event_type="state_change",
            from_agent=agent_id,
            payload={"status": new_status, "task": task},
        )
        return await self.publish("agent_state", event)

    async def publish_task_output(
        self, from_agent: str, to_agent: str, output: dict
    ) -> str:
        """Convenience: publish task completion output."""
        event = AgentEvent(
            event_type="task_output",
            from_agent=from_agent,
            to_agent=to_agent,
            payload=output,
        )
        return await self.publish("task_output", event)

    async def publish_alert(
        self, agent_id: str, level: str, title: str, description: str
    ) -> str:
        """Convenience: publish an alert."""
        event = AgentEvent(
            event_type="alert",
            from_agent=agent_id,
            payload={
                "level": level,
                "title": title,
                "description": description,
            },
        )
        return await self.publish("alert", event)


# Singleton
_bus: MessageBus | None = None


async def get_message_bus(redis_url: str = "redis://localhost:6379/0") -> MessageBus:
    global _bus
    if _bus is None:
        _bus = MessageBus(redis_url)
        await _bus.connect()
    return _bus
