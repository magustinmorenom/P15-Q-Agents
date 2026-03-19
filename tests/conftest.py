"""Shared test fixtures for Q-Agents."""

import pytest


@pytest.fixture
def sample_agent_data():
    """Sample agent data for testing."""
    return {
        "agent_id": "agent_001",
        "agent_name": "Mission Control",
        "layer": "layer_01_observabilidad",
        "status": "IDLE",
        "current_task": None,
        "error_count": 0,
        "tasks_completed": 0,
    }


@pytest.fixture
def sample_event_data():
    """Sample event data for testing."""
    return {
        "event_type": "state_change",
        "from_agent": "agent_001",
        "to_agent": None,
        "payload": {"status": "ACTIVE", "task": "monitoring"},
    }


@pytest.fixture
def all_agent_ids():
    """All 27 agent IDs."""
    return [f"agent_{i:03d}" for i in range(1, 28) if i != 19 or True]
    # Note: agent_019 is DBA, agent_020 is Refactor (numbering gap in layer 7)
