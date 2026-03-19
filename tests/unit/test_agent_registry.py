"""Tests for agent registry."""

import pytest

from src.infrastructure.agent_registry.models import AgentRecord, AgentStatus
from src.infrastructure.agent_registry.registry import AgentRegistry


@pytest.fixture
def registry():
    r = AgentRegistry()
    r.register(AgentRecord(
        agent_id="agent_001",
        agent_name="Mission Control",
        layer="layer_01_observabilidad",
    ))
    r.register(AgentRecord(
        agent_id="agent_002",
        agent_name="Orchestrator",
        layer="layer_02_gobierno",
    ))
    return r


def test_register_and_get(registry):
    agent = registry.get("agent_001")
    assert agent is not None
    assert agent.agent_name == "Mission Control"
    assert agent.status == AgentStatus.IDLE


def test_get_all(registry):
    agents = registry.get_all()
    assert len(agents) == 2


def test_get_by_status(registry):
    idle = registry.get_by_status(AgentStatus.IDLE)
    assert len(idle) == 2


def test_get_by_layer(registry):
    layer1 = registry.get_by_layer("layer_01_observabilidad")
    assert len(layer1) == 1
    assert layer1[0].agent_id == "agent_001"


@pytest.mark.asyncio
async def test_valid_transition(registry):
    agent = await registry.transition("agent_001", AgentStatus.ACTIVE, "monitoring")
    assert agent.status == AgentStatus.ACTIVE
    assert agent.current_task == "monitoring"


@pytest.mark.asyncio
async def test_invalid_transition(registry):
    with pytest.raises(ValueError, match="Invalid transition"):
        await registry.transition("agent_001", AgentStatus.COMPLETED)


@pytest.mark.asyncio
async def test_error_increments_count(registry):
    await registry.transition("agent_001", AgentStatus.ACTIVE, "task1")
    await registry.transition("agent_001", AgentStatus.ERROR)
    agent = registry.get("agent_001")
    assert agent.error_count == 1


@pytest.mark.asyncio
async def test_completed_increments_tasks(registry):
    await registry.transition("agent_001", AgentStatus.ACTIVE, "task1")
    await registry.transition("agent_001", AgentStatus.COMPLETED)
    agent = registry.get("agent_001")
    assert agent.tasks_completed == 1
    assert agent.current_task is None
