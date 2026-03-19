"""Agent #022 — Drift / Audit.

Auditor de desvios macro. Compara plan contra realidad en 5 dimensiones.
No bloquea — informa y recomienda.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.metrics_calculator_tool import MetricsCalculatorTool


@CrewBase
class DriftAuditCrew:
    """Agent #022 — Drift / Audit"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def drift_audit(self) -> Agent:
        return Agent(
            config=self.agents_config["drift_audit"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                ContextManagerAPITool(),
                MetricsCalculatorTool(),
                MessageBusTool(),
            ],
            max_iter=8,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def measure_drift(self) -> Task:
        return Task(config=self.tasks_config["measure_drift"])

    @task
    def detect_scope_creep(self) -> Task:
        return Task(config=self.tasks_config["detect_scope_creep"])

    @task
    def validate_decisions(self) -> Task:
        return Task(config=self.tasks_config["validate_decisions"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
