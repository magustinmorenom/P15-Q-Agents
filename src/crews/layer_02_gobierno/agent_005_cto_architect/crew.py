"""Agent #005 — CTO / Chief Architect.

Autoridad tecnica maxima. Define stack, patrones, security baseline,
scaffolding standards, decisiones tecnicas en ADRs.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.web_search_tool import WebSearchTool


@CrewBase
class CTOArchitectCrew:
    """Agent #005 — CTO / Chief Architect"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def cto_architect(self) -> Agent:
        return Agent(
            config=self.agents_config["cto_architect"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                ContextManagerAPITool(),
                WebSearchTool(),
                MessageBusTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=True,
        )

    @task
    def make_architecture_decisions(self) -> Task:
        return Task(config=self.tasks_config["make_architecture_decisions"])

    @task
    def define_standards(self) -> Task:
        return Task(config=self.tasks_config["define_standards"])

    @task
    def evaluate_stack(self) -> Task:
        return Task(config=self.tasks_config["evaluate_stack"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
