"""Agent #003 — Product Owner.

Dueno del producto. Prioriza backlog con WSJF, escribe criterios de
aceptacion Given-When-Then, valida releases, gestiona roadmap.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.backlog_manager_api_tool import BacklogManagerAPITool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class ProductOwnerCrew:
    """Agent #003 — Product Owner"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def product_owner(self) -> Agent:
        return Agent(
            config=self.agents_config["product_owner"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                ContextManagerAPITool(),
                BacklogManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=8,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def prioritize_backlog(self) -> Task:
        return Task(config=self.tasks_config["prioritize_backlog"])

    @task
    def write_acceptance_criteria(self) -> Task:
        return Task(config=self.tasks_config["write_acceptance_criteria"])

    @task
    def validate_release(self) -> Task:
        return Task(config=self.tasks_config["validate_release"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
