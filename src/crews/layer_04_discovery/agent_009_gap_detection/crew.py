"""Agent #009 — Gap Detection.

Detector de huecos en requerimientos. Busca requisitos faltantes,
edge cases, reglas incompletas, contradicciones.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.vector_search_tool import VectorSearchTool


@CrewBase
class GapDetectionCrew:
    """Agent #009 — Gap Detection"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def gap_detector(self) -> Agent:
        return Agent(
            config=self.agents_config["gap_detector"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                ContextManagerAPITool(),
                VectorSearchTool(),
                MessageBusTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def analyze_gaps(self) -> Task:
        return Task(config=self.tasks_config["analyze_gaps"])

    @task
    def cross_reference(self) -> Task:
        return Task(config=self.tasks_config["cross_reference"])

    @task
    def detect_contradictions(self) -> Task:
        return Task(config=self.tasks_config["detect_contradictions"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
