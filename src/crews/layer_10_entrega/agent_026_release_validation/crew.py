"""Agent #026 — Release Validation.

Ultimo checkpoint antes de produccion. Consolida validaciones de TODOS
los agentes de control. GO/NO GO.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.agent_registry_tool import AgentRegistryTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.health_check_tool import HealthCheckTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class ReleaseValidationCrew:
    """Agent #026 — Release Validation"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def release_validation(self) -> Agent:
        return Agent(
            config=self.agents_config["release_validation"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                ContextManagerAPITool(),
                AgentRegistryTool(),
                HealthCheckTool(),
                MessageBusTool(),
            ],
            max_iter=6,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def compile_validations(self) -> Task:
        return Task(config=self.tasks_config["compile_validations"])

    @task
    def execute_checklist(self) -> Task:
        return Task(config=self.tasks_config["execute_checklist"])

    @task
    def make_go_nogo(self) -> Task:
        return Task(config=self.tasks_config["make_go_nogo"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
