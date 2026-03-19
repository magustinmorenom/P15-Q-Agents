"""Handler registry for message bus events."""

from collections.abc import Callable, Coroutine
from typing import Any

from src.infrastructure.message_bus.events import AgentEvent

EventHandler = Callable[[AgentEvent], Coroutine[Any, Any, None]]


class HandlerRegistry:
    """Registry for event handlers by event type."""

    def __init__(self):
        self._handlers: dict[str, list[EventHandler]] = {}

    def register(self, event_type: str, handler: EventHandler) -> None:
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    def unregister(self, event_type: str, handler: EventHandler) -> None:
        if event_type in self._handlers:
            self._handlers[event_type].remove(handler)

    async def dispatch(self, event: AgentEvent) -> None:
        handlers = self._handlers.get(event.event_type, [])
        for handler in handlers:
            await handler(event)

    def get_handlers(self, event_type: str) -> list[EventHandler]:
        return self._handlers.get(event_type, [])


# Global registry
handler_registry = HandlerRegistry()
