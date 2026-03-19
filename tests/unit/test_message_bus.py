"""Tests for message bus events."""

from datetime import datetime, timezone

from src.infrastructure.message_bus.events import (
    AgentEvent,
    AlertEvent,
    StateChangeEvent,
    TaskOutputEvent,
)


def test_agent_event_creation():
    event = AgentEvent(
        event_type="test",
        from_agent="agent_001",
        payload={"key": "value"},
    )
    assert event.event_id is not None
    assert event.timestamp is not None
    assert event.from_agent == "agent_001"
    assert event.to_agent is None
    assert event.payload == {"key": "value"}


def test_state_change_event():
    event = StateChangeEvent(
        from_agent="agent_001",
        payload={"status": "ACTIVE"},
    )
    assert event.event_type == "state_change"


def test_task_output_event():
    event = TaskOutputEvent(
        from_agent="agent_016",
        to_agent="agent_018",
        payload={"task_id": "US-001", "result": "success"},
    )
    assert event.event_type == "task_output"
    assert event.to_agent == "agent_018"


def test_alert_event():
    event = AlertEvent(
        from_agent="agent_001",
        payload={"level": "WARNING", "title": "High latency"},
    )
    assert event.event_type == "alert"


def test_event_serialization():
    event = AgentEvent(
        event_type="test",
        from_agent="agent_001",
    )
    json_str = event.model_dump_json()
    restored = AgentEvent.model_validate_json(json_str)
    assert restored.event_id == event.event_id
    assert restored.from_agent == "agent_001"
