"""Agent #024 — Learning Agent.

Motor de mejora continua. Analiza errores y patrones de TODOS los agentes
para proponer mejoras a skills, backstories, reglas. Opera sobre los
agentes, no sobre el producto.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.metrics_calculator_tool import MetricsCalculatorTool


@CrewBase
class LearningCrew:
    """Agent #024 — Learning Agent"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def learning(self) -> Agent:
        return Agent(
            config=self.agents_config["learning"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                ContextManagerAPITool(),
                MetricsCalculatorTool(),
                MessageBusTool(),
                FileWriterTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def analyze_patterns(self) -> Task:
        return Task(config=self.tasks_config["analyze_patterns"])

    @task
    def propose_improvements(self) -> Task:
        return Task(config=self.tasks_config["propose_improvements"])

    @task
    def run_retrospective(self) -> Task:
        return Task(config=self.tasks_config["run_retrospective"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
