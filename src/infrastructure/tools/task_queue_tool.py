"""Task queue tool for managing work items."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class TaskQueueInput(BaseModel):
    action: str = Field(description="Action: 'push', 'pop', 'peek', 'list', 'status'")
    task_id: str | None = Field(default=None, description="Task ID")
    priority: int = Field(default=1, description="Priority (1=highest, 5=lowest)")
    payload: dict = Field(default_factory=dict, description="Task data")


class TaskQueueTool(BaseTool):
    name: str = "task_queue"
    description: str = "Manage the task queue for agent work assignment. Push, pop, and inspect tasks."
    args_schema: type[BaseModel] = TaskQueueInput

    # In-memory queue (would be Redis-backed in production)
    _queue: list[dict] = []

    def _run(
        self,
        action: str,
        task_id: str | None = None,
        priority: int = 1,
        payload: dict | None = None,
    ) -> str:
        if action == "push":
            item = {"task_id": task_id, "priority": priority, "payload": payload or {}}
            self._queue.append(item)
            self._queue.sort(key=lambda x: x["priority"])
            return f"Task {task_id} added to queue (priority: {priority}). Queue size: {len(self._queue)}"

        elif action == "pop":
            if not self._queue:
                return "Queue is empty."
            item = self._queue.pop(0)
            return f"Popped task: {item}"

        elif action == "peek":
            if not self._queue:
                return "Queue is empty."
            return f"Next task: {self._queue[0]}"

        elif action == "list":
            if not self._queue:
                return "Queue is empty."
            lines = [f"{i+1}. {t['task_id']} (p={t['priority']})" for i, t in enumerate(self._queue[:20])]
            return "\n".join(lines)

        elif action == "status":
            return f"Queue size: {len(self._queue)}"

        return f"Unknown action: {action}"
