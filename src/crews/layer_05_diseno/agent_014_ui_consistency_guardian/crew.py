"""Agent #014 — UI Consistency Guardian.

Vigilante de coherencia visual. Compara iteraciones contra estado aprobado.
Poder de bloqueo: nada avanza si hay regresion no justificada.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.figma_mcp_tool import FigmaMCPTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class UIConsistencyGuardianCrew:
    """Agent #014 — UI Consistency Guardian"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def ui_consistency_guardian(self) -> Agent:
        return Agent(
            config=self.agents_config["ui_consistency_guardian"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                FigmaMCPTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=8,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def detect_regressions(self) -> Task:
        return Task(config=self.tasks_config["detect_regressions"])

    @task
    def audit_design_system(self) -> Task:
        return Task(config=self.tasks_config["audit_design_system"])

    @task
    def generate_consistency_report(self) -> Task:
        return Task(config=self.tasks_config["generate_consistency_report"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
