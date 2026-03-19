"""Agent #004 — Project Manager.

Planificador de sprints, tracker de velocity, gestor de riesgos,
reportador event-driven. Gestiona capacidad y burndown.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.metrics_calculator_tool import MetricsCalculatorTool


@CrewBase
class ProjectManagerCrew:
    """Agent #004 — Project Manager"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def project_manager(self) -> Agent:
        return Agent(
            config=self.agents_config["project_manager"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                ContextManagerAPITool(),
                MetricsCalculatorTool(),
                MessageBusTool(),
            ],
            max_iter=8,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def plan_sprint(self) -> Task:
        return Task(config=self.tasks_config["plan_sprint"])

    @task
    def track_velocity(self) -> Task:
        return Task(config=self.tasks_config["track_velocity"])

    @task
    def manage_risks(self) -> Task:
        return Task(config=self.tasks_config["manage_risks"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
