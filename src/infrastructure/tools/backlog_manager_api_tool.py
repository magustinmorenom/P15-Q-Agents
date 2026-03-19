"""Backlog manager API tool — CRUD operations on backlog items."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class BacklogManagerInput(BaseModel):
    action: str = Field(description="Action: 'add', 'get', 'update', 'list', 'prioritize', 'search'")
    item_id: str | None = Field(default=None, description="Backlog item ID")
    item_type: str = Field(default="US", description="Item type: US, BR, UC, TASK, BUG")
    title: str | None = Field(default=None, description="Item title")
    description: str | None = Field(default=None, description="Item description")
    priority: int | None = Field(default=None, description="Priority (1=highest)")
    status: str | None = Field(default=None, description="Status: todo, in_progress, review, done")
    module: str | None = Field(default=None, description="Module name")


class BacklogManagerAPITool(BaseTool):
    name: str = "backlog_manager_api"
    description: str = "Manage backlog items: user stories, bugs, tasks. Create, read, update, prioritize."
    args_schema: type[BaseModel] = BacklogManagerInput

    _backlog: dict[str, dict] = {}

    def _run(
        self,
        action: str,
        item_id: str | None = None,
        item_type: str = "US",
        title: str | None = None,
        description: str | None = None,
        priority: int | None = None,
        status: str | None = None,
        module: str | None = None,
    ) -> str:
        if action == "add":
            import uuid
            new_id = item_id or f"{item_type}-{uuid.uuid4().hex[:6]}"
            self._backlog[new_id] = {
                "id": new_id, "type": item_type, "title": title,
                "description": description, "priority": priority or 3,
                "status": status or "todo", "module": module,
            }
            return f"Created backlog item: {new_id} — {title}"

        elif action == "get" and item_id:
            item = self._backlog.get(item_id)
            return str(item) if item else f"Item {item_id} not found."

        elif action == "list":
            items = sorted(self._backlog.values(), key=lambda x: x.get("priority", 99))
            if not items:
                return "Backlog is empty."
            lines = [f"{i['id']} | P{i['priority']} | {i['status']} | {i['title']}" for i in items[:20]]
            return "\n".join(lines)

        elif action == "update" and item_id:
            if item_id not in self._backlog:
                return f"Item {item_id} not found."
            if title:
                self._backlog[item_id]["title"] = title
            if priority:
                self._backlog[item_id]["priority"] = priority
            if status:
                self._backlog[item_id]["status"] = status
            return f"Updated {item_id}."

        return f"Unknown action: {action}"
