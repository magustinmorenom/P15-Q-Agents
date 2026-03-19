"""Config loader — reads agents.yaml + tasks.yaml and substitutes template variables."""

from __future__ import annotations

from pathlib import Path

import yaml


def load_agent_config(crew_dir: Path, inputs: dict) -> dict:
    """Load agents.yaml + tasks.yaml and substitute template variables.

    Returns {"agents": {...}, "tasks": {...}} with all {var} placeholders resolved.
    """
    agents_path = crew_dir / "config" / "agents.yaml"
    tasks_path = crew_dir / "config" / "tasks.yaml"

    agents = yaml.safe_load(agents_path.read_text(encoding="utf-8"))
    tasks = yaml.safe_load(tasks_path.read_text(encoding="utf-8"))

    # Substitute {project_name}, {user_requirements}, {modulo}, {module_name}, etc.
    safe_inputs = _safe_format_map(inputs)

    for _key, agent_cfg in agents.items():
        for field in ("role", "goal", "backstory"):
            if field in agent_cfg and isinstance(agent_cfg[field], str):
                agent_cfg[field] = agent_cfg[field].format_map(safe_inputs)

    for _key, task_cfg in tasks.items():
        for field in ("description", "expected_output"):
            if field in task_cfg and isinstance(task_cfg[field], str):
                task_cfg[field] = task_cfg[field].format_map(safe_inputs)

    return {"agents": agents, "tasks": tasks}


class _safe_format_map(dict):
    """Dict subclass that returns '{key}' for missing keys instead of raising KeyError."""

    def __missing__(self, key: str) -> str:
        return "{" + key + "}"
