"""Agent #021 — Architecture Governance.

Guardian de la arquitectura. Verifica que codigo respete SAD, ADRs,
contratos, scaffolding, bounded contexts. Poder de bloqueo.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.git_tool import GitTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class ArchitectureGovernanceCrew:
    """Agent #021 — Architecture Governance"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def architecture_governance(self) -> Agent:
        return Agent(
            config=self.agents_config["architecture_governance"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                GitTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def audit_pr(self) -> Task:
        return Task(config=self.tasks_config["audit_pr"])

    @task
    def enforce_boundaries(self) -> Task:
        return Task(config=self.tasks_config["enforce_boundaries"])

    @task
    def audit_dependencies(self) -> Task:
        return Task(config=self.tasks_config["audit_dependencies"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
