"""Agent #011 — Backlog Manager.

Administrador del backlog. Normaliza historias al formato estandar,
asigna IDs (US-NNN), vincula con BR/UC, detecta duplicados.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.backlog_manager_api_tool import BacklogManagerAPITool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.vector_search_tool import VectorSearchTool


@CrewBase
class BacklogManagerCrew:
    """Agent #011 — Backlog Manager"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def backlog_manager(self) -> Agent:
        return Agent(
            config=self.agents_config["backlog_manager"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                ContextManagerAPITool(),
                BacklogManagerAPITool(),
                MessageBusTool(),
                VectorSearchTool(),
            ],
            max_iter=8,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def normalize_stories(self) -> Task:
        return Task(config=self.tasks_config["normalize_stories"])

    @task
    def detect_duplicates(self) -> Task:
        return Task(config=self.tasks_config["detect_duplicates"])

    @task
    def calculate_metrics(self) -> Task:
        return Task(config=self.tasks_config["calculate_metrics"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
