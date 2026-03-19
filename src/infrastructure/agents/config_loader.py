"""Config loader — reads agents.yaml + tasks.yaml and substitutes template variables."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

# Template variables that we actually substitute (everything else is left as-is)
_TEMPLATE_RE = re.compile(r"\{(\w+)\}")


def _substitute(text: str, inputs: dict) -> str:
    """Replace only known {variable} placeholders, leaving everything else untouched.

    This avoids Python's format_map() which chokes on YAML content like
    {on_track: boolean} or {available_agents, buffer_pct} that look like
    format specs but aren't template variables.
    """
    def _replacer(match: re.Match) -> str:
        key = match.group(1)
        if key in inputs:
            return str(inputs[key])
        return match.group(0)  # leave {unknown_key} as-is
    return _TEMPLATE_RE.sub(_replacer, text)


def load_agent_config(crew_dir: Path, inputs: dict) -> dict:
    """Load agents.yaml + tasks.yaml and substitute template variables.

    Returns {"agents": {...}, "tasks": {...}} with all {var} placeholders resolved.
    """
    agents_path = crew_dir / "config" / "agents.yaml"
    tasks_path = crew_dir / "config" / "tasks.yaml"

    agents = yaml.safe_load(agents_path.read_text(encoding="utf-8"))
    tasks = yaml.safe_load(tasks_path.read_text(encoding="utf-8"))

    for _key, agent_cfg in agents.items():
        for field in ("role", "goal", "backstory"):
            if field in agent_cfg and isinstance(agent_cfg[field], str):
                agent_cfg[field] = _substitute(agent_cfg[field], inputs)

    for _key, task_cfg in tasks.items():
        for field in ("description", "expected_output"):
            if field in task_cfg and isinstance(task_cfg[field], str):
                task_cfg[field] = _substitute(task_cfg[field], inputs)

    return {"agents": agents, "tasks": tasks}
