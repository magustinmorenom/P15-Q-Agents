"""Agent #027 — Context Manager.

Agente transversal que gestiona TODO el conocimiento. Almacena, indexa,
segmenta, versiona y entrega contexto relevante a cada agente segun su rol.
Opera como daemon — siempre activo.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.database_query_tool import DatabaseQueryTool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.vector_search_tool import VectorSearchTool


@CrewBase
class ContextManagerCrew:
    """Agent #027 — Context Manager"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def context_manager(self) -> Agent:
        return Agent(
            config=self.agents_config["context_manager"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                DirectoryReadTool(),
                DatabaseQueryTool(),
                VectorSearchTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=6,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def receive_document(self) -> Task:
        return Task(config=self.tasks_config["receive_document"])

    @task
    def deliver_context(self) -> Task:
        return Task(config=self.tasks_config["deliver_context"])

    @task
    def search_context(self) -> Task:
        return Task(config=self.tasks_config["search_context"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
