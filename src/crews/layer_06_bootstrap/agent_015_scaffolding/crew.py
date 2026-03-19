"""Agent #015 — Scaffolding.

Constructor de la base tecnica. Genera repo completo: estructura,
configs, CI/CD, Docker. Se ejecuta 1 vez al inicio + on-demand.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.code_interpreter_tool import CodeInterpreterTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.docker_tool import DockerTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.git_tool import GitTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class ScaffoldingCrew:
    """Agent #015 — Scaffolding"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def scaffolding(self) -> Agent:
        return Agent(
            config=self.agents_config["scaffolding"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                DirectoryReadTool(),
                CodeInterpreterTool(),
                DockerTool(),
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
    def bootstrap_project(self) -> Task:
        return Task(config=self.tasks_config["bootstrap_project"])

    @task
    def scaffold_module(self) -> Task:
        return Task(config=self.tasks_config["scaffold_module"])

    @task
    def setup_cicd(self) -> Task:
        return Task(config=self.tasks_config["setup_cicd"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
