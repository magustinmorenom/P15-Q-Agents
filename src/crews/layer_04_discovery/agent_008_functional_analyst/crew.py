"""Agent #008 — Functional Analyst.

Relevador principal. Conduce entrevistas estructuradas, produce historias
INVEST, reglas de negocio SI/ENTONCES/SINO, casos de uso completos.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.client_platform_api_tool import ClientPlatformAPITool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class FunctionalAnalystCrew:
    """Agent #008 — Functional Analyst"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def functional_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["functional_analyst"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                ContextManagerAPITool(),
                ClientPlatformAPITool(),
                MessageBusTool(),
            ],
            max_iter=15,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def conduct_elicitation(self) -> Task:
        return Task(config=self.tasks_config["conduct_elicitation"])

    @task
    def write_user_stories(self) -> Task:
        return Task(config=self.tasks_config["write_user_stories"])

    @task
    def document_business_rules(self) -> Task:
        return Task(config=self.tasks_config["document_business_rules"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
