"""Agent #025 — CI/CD Agent.

Operador del pipeline CI/CD. Monitorea builds, diagnostica fallos,
gestiona deploys, ejecuta rollbacks.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.code_interpreter_tool import CodeInterpreterTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.docker_tool import DockerTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.git_tool import GitTool
from src.infrastructure.tools.health_check_tool import HealthCheckTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class CICDCrew:
    """Agent #025 — CI/CD Agent"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def cicd(self) -> Agent:
        return Agent(
            config=self.agents_config["cicd"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                DockerTool(),
                GitTool(),
                CodeInterpreterTool(),
                HealthCheckTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=8,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def diagnose_build(self) -> Task:
        return Task(config=self.tasks_config["diagnose_build"])

    @task
    def manage_deploy(self) -> Task:
        return Task(config=self.tasks_config["manage_deploy"])

    @task
    def execute_rollback(self) -> Task:
        return Task(config=self.tasks_config["execute_rollback"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
