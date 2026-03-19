"""Agent #020 — Refactor Agent.

Especialista en mejora continua. Detecta code smells y refactoriza
sin cambiar comportamiento externo. Solo toca codigo mergeado y aprobado.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.code_interpreter_tool import CodeInterpreterTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.git_tool import GitTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class RefactorCrew:
    """Agent #020 — Refactor Agent"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def refactor(self) -> Agent:
        return Agent(
            config=self.agents_config["refactor"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                DirectoryReadTool(),
                CodeInterpreterTool(),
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
    def detect_smells(self) -> Task:
        return Task(config=self.tasks_config["detect_smells"])

    @task
    def apply_refactoring(self) -> Task:
        return Task(config=self.tasks_config["apply_refactoring"])

    @task
    def track_tech_debt(self) -> Task:
        return Task(config=self.tasks_config["track_tech_debt"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
