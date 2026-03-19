"""Agent #023 — Security Agent — agent module (Anthropic SDK direct).

Especialista de seguridad. Escanea codigo, dependencias, secrets,
OWASP Top 10, auth/authz. Poder de bloqueo pre-release.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

from src.infrastructure.agents.config_loader import load_agent_config
from src.infrastructure.agents.agent_runner import AgentRunner
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.code_interpreter_tool import CodeInterpreterTool
from src.infrastructure.tools.git_tool import GitTool
from src.infrastructure.tools.web_search_tool import WebSearchTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool

if TYPE_CHECKING:
    from src.infrastructure.agents.callbacks import AgentCallbacks

CREW_DIR = Path(__file__).parent
TOOLS = [
    FileReadTool(),
    DirectoryReadTool(),
    CodeInterpreterTool(),
    GitTool(),
    WebSearchTool(),
    ContextManagerAPITool(),
    MessageBusTool(),
    FileWriterTool(),
]
MAX_ITER = 12


def run(client: Any, model_config: dict, inputs: dict, callbacks: AgentCallbacks | None = None) -> str:
    """Execute security tasks sequentially."""
    config = load_agent_config(CREW_DIR, inputs)
    agent_cfg = config["agents"]["security"]

    system_prompt = (
        f"Rol: {agent_cfg['role']}\n"
        f"Objetivo: {agent_cfg['goal']}\n"
        f"Contexto: {agent_cfg['backstory']}"
    )

    results = []
    for task_key, task_cfg in config["tasks"].items():
        context = "\n\n".join(results) if results else ""
        task_prompt = (
            f"{task_cfg['description']}\n\n"
            f"Resultado esperado:\n{task_cfg['expected_output']}"
        )
        if context:
            task_prompt = f"Contexto de tareas anteriores:\n{context}\n\n{task_prompt}"

        if callbacks:
            callbacks.on_task_start(task_key)

        runner = AgentRunner(client, **model_config, max_iter=MAX_ITER)
        result = runner.run(system_prompt, task_prompt, TOOLS, callbacks)
        results.append(result)

        if callbacks:
            callbacks.on_task_complete(task_key, result)

    return results[-1] if results else ""
