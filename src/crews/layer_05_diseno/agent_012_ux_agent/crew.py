"""Agent #012 — UX Agent.

Disenador de experiencia. Define estructura, navegacion y flujos.
Produce user flows (Mermaid), wireframes baja fidelidad, mapa de navegacion.
Output es input del UI Agent.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.figma_mcp_tool import FigmaMCPTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.mermaid_generator_tool import MermaidGeneratorTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class UXAgentCrew:
    """Agent #012 — UX Agent"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def ux_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["ux_agent"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                MermaidGeneratorTool(),
                FigmaMCPTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def design_user_flows(self) -> Task:
        return Task(config=self.tasks_config["design_user_flows"])

    @task
    def create_wireframes(self) -> Task:
        return Task(config=self.tasks_config["create_wireframes"])

    @task
    def create_navigation_map(self) -> Task:
        return Task(config=self.tasks_config["create_navigation_map"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
