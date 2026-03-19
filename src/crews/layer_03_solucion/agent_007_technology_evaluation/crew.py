"""Agent #007 — Technology Evaluation.

Evaluador imparcial de tecnologias. Compara opciones con scoring ponderado,
analiza ecosistema, investiga benchmarks. NUNCA incluye recomendacion.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.web_search_tool import WebSearchTool


@CrewBase
class TechnologyEvaluationCrew:
    """Agent #007 — Technology Evaluation"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def technology_evaluator(self) -> Agent:
        return Agent(
            config=self.agents_config["technology_evaluator"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                WebSearchTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=12,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def evaluate_technology(self) -> Task:
        return Task(config=self.tasks_config["evaluate_technology"])

    @task
    def research_benchmarks(self) -> Task:
        return Task(config=self.tasks_config["research_benchmarks"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
