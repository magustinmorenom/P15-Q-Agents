"""Agent #019 — DBA Agent.

DBA completo: schema design, migrations, query optimization,
data integrity, seed data. Poder de bloqueo sobre migrations.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.code_interpreter_tool import CodeInterpreterTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.database_query_tool import DatabaseQueryTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class DBACrew:
    """Agent #019 — DBA Agent"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def dba(self) -> Agent:
        return Agent(
            config=self.agents_config["dba"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                DatabaseQueryTool(),
                CodeInterpreterTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def design_schema(self) -> Task:
        return Task(config=self.tasks_config["design_schema"])

    @task
    def review_migration(self) -> Task:
        return Task(config=self.tasks_config["review_migration"])

    @task
    def optimize_queries(self) -> Task:
        return Task(config=self.tasks_config["optimize_queries"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
