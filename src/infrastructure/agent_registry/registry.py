"""Agent state registry — tracks runtime state of all 27 agents."""

from datetime import datetime, timezone

from src.infrastructure.agent_registry.models import AgentRecord, AgentStatus
from src.infrastructure.message_bus.bus import MessageBus

# Valid state transitions
TRANSITIONS: dict[AgentStatus, set[AgentStatus]] = {
    AgentStatus.IDLE: {AgentStatus.ACTIVE, AgentStatus.PAUSED},
    AgentStatus.ACTIVE: {AgentStatus.IDLE, AgentStatus.WAITING, AgentStatus.ERROR, AgentStatus.COMPLETED, AgentStatus.PAUSED},
    AgentStatus.WAITING: {AgentStatus.ACTIVE, AgentStatus.ERROR, AgentStatus.PAUSED},
    AgentStatus.ERROR: {AgentStatus.IDLE, AgentStatus.ACTIVE, AgentStatus.PAUSED},
    AgentStatus.PAUSED: {AgentStatus.IDLE, AgentStatus.ACTIVE},
    AgentStatus.COMPLETED: {AgentStatus.IDLE},
}


class AgentRegistry:
    """In-memory registry with optional DB persistence and message bus notifications."""

    def __init__(self, message_bus: MessageBus | None = None):
        self._agents: dict[str, AgentRecord] = {}
        self._bus = message_bus

    def register(self, record: AgentRecord) -> None:
        self._agents[record.agent_id] = record

    def get(self, agent_id: str) -> AgentRecord | None:
        return self._agents.get(agent_id)

    def get_all(self) -> list[AgentRecord]:
        return list(self._agents.values())

    def get_by_status(self, status: AgentStatus) -> list[AgentRecord]:
        return [a for a in self._agents.values() if a.status == status]

    def get_by_layer(self, layer: str) -> list[AgentRecord]:
        return [a for a in self._agents.values() if a.layer == layer]

    async def transition(
        self, agent_id: str, new_status: AgentStatus, task: str | None = None
    ) -> AgentRecord:
        """Transition an agent to a new status with validation."""
        record = self._agents.get(agent_id)
        if record is None:
            raise ValueError(f"Agent {agent_id} not registered")

        valid = TRANSITIONS.get(record.status, set())
        if new_status not in valid:
            raise ValueError(
                f"Invalid transition: {record.status} → {new_status} for {agent_id}"
            )

        record.status = new_status
        record.last_heartbeat = datetime.now(timezone.utc)

        if new_status == AgentStatus.ACTIVE:
            record.current_task = task
            record.started_at = datetime.now(timezone.utc)
        elif new_status in (AgentStatus.COMPLETED, AgentStatus.IDLE):
            if new_status == AgentStatus.COMPLETED:
                record.tasks_completed += 1
            record.current_task = None
        elif new_status == AgentStatus.ERROR:
            record.error_count += 1

        # Notify via message bus
        if self._bus:
            await self._bus.publish_state_change(agent_id, new_status, task)

        return record

    async def heartbeat(self, agent_id: str) -> None:
        record = self._agents.get(agent_id)
        if record:
            record.last_heartbeat = datetime.now(timezone.utc)
