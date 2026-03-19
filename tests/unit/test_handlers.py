"""Tests for event handler registry."""

import pytest

from src.infrastructure.message_bus.events import AgentEvent
from src.infrastructure.message_bus.handlers import HandlerRegistry


@pytest.fixture
def registry():
    return HandlerRegistry()


def test_register_handler(registry):
    async def handler(event):
        pass
    registry.register("test", handler)
    assert len(registry.get_handlers("test")) == 1


def test_unregister_handler(registry):
    async def handler(event):
        pass
    registry.register("test", handler)
    registry.unregister("test", handler)
    assert len(registry.get_handlers("test")) == 0


@pytest.mark.asyncio
async def test_dispatch(registry):
    received = []

    async def handler(event):
        received.append(event)

    registry.register("state_change", handler)
    event = AgentEvent(event_type="state_change", from_agent="agent_001")
    await registry.dispatch(event)
    assert len(received) == 1
    assert received[0].from_agent == "agent_001"


def test_get_handlers_empty(registry):
    assert registry.get_handlers("nonexistent") == []
