"""Dependency graph tool for tracking task dependencies."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class DependencyGraphInput(BaseModel):
    action: str = Field(description="Action: 'add_dep', 'remove_dep', 'check', 'get_ready', 'visualize'")
    task_id: str | None = Field(default=None, description="Task ID")
    depends_on: str | None = Field(default=None, description="Task ID this depends on")
    dep_type: str = Field(default="hard", description="Dependency type: 'hard' or 'soft'")


class DependencyGraphTool(BaseTool):
    name: str = "dependency_graph"
    description: str = "Manage task dependencies. Track hard (blocking) and soft (mock-first) dependencies."
    args_schema: type[BaseModel] = DependencyGraphInput

    _graph: dict[str, list[dict]] = {}  # task_id -> [{"depends_on": ..., "type": ...}]
    _completed: set[str] = set()

    def _run(
        self,
        action: str,
        task_id: str | None = None,
        depends_on: str | None = None,
        dep_type: str = "hard",
    ) -> str:
        if action == "add_dep" and task_id and depends_on:
            if task_id not in self._graph:
                self._graph[task_id] = []
            # Check for circular dependency
            if self._has_path(depends_on, task_id):
                return f"CIRCULAR DEPENDENCY DETECTED: {task_id} → {depends_on} → ... → {task_id}. PROHIBITED."
            self._graph[task_id].append({"depends_on": depends_on, "type": dep_type})
            return f"Dependency added: {task_id} depends on {depends_on} ({dep_type})"

        elif action == "check" and task_id:
            deps = self._graph.get(task_id, [])
            if not deps:
                return f"Task {task_id} has no dependencies — ready to execute."
            blocked = [d for d in deps if d["type"] == "hard" and d["depends_on"] not in self._completed]
            if blocked:
                blockers = ", ".join(d["depends_on"] for d in blocked)
                return f"Task {task_id} BLOCKED by: {blockers}"
            return f"Task {task_id} is ready (all hard deps satisfied)."

        elif action == "get_ready":
            ready = []
            for tid in self._graph:
                deps = self._graph[tid]
                hard_deps = [d for d in deps if d["type"] == "hard"]
                if all(d["depends_on"] in self._completed for d in hard_deps):
                    ready.append(tid)
            return f"Ready tasks: {', '.join(ready)}" if ready else "No tasks ready."

        elif action == "visualize":
            lines = ["graph TD"]
            for tid, deps in self._graph.items():
                for dep in deps:
                    style = "-->" if dep["type"] == "hard" else "-.->|soft|"
                    lines.append(f"    {dep['depends_on']} {style} {tid}")
            return "\n".join(lines) if len(lines) > 1 else "Empty dependency graph."

        return f"Unknown action: {action}"

    def _has_path(self, from_id: str, to_id: str, visited: set | None = None) -> bool:
        if visited is None:
            visited = set()
        if from_id == to_id:
            return True
        if from_id in visited:
            return False
        visited.add(from_id)
        for dep in self._graph.get(from_id, []):
            if self._has_path(dep["depends_on"], to_id, visited):
                return True
        return False
