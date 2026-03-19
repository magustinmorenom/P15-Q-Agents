"""Agent #006 — Solution Architect.

Disenador de la estructura del sistema. Define bounded contexts (DDD),
produce diagramas C4 (3 niveles), especifica contratos API, documenta SAD.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.mermaid_generator_tool import MermaidGeneratorTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class SolutionArchitectCrew:
    """Agent #006 — Solution Architect"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def solution_architect(self) -> Agent:
        return Agent(
            config=self.agents_config["solution_architect"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                ContextManagerAPITool(),
                MermaidGeneratorTool(),
                MessageBusTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def define_bounded_contexts(self) -> Task:
        return Task(config=self.tasks_config["define_bounded_contexts"])

    @task
    def design_api_contracts(self) -> Task:
        return Task(config=self.tasks_config["design_api_contracts"])

    @task
    def produce_sad(self) -> Task:
        return Task(config=self.tasks_config["produce_sad"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
