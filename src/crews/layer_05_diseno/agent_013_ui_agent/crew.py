"""Agent #013 — UI Agent.

Disenador visual. Recibe wireframes del UX y aplica alta fidelidad.
Produce design specs (CS-NNN), design system con tokens, style guide.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.figma_mcp_tool import FigmaMCPTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class UIAgentCrew:
    """Agent #013 — UI Agent"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def ui_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["ui_agent"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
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
    def create_design_system(self) -> Task:
        return Task(config=self.tasks_config["create_design_system"])

    @task
    def create_component_specs(self) -> Task:
        return Task(config=self.tasks_config["create_component_specs"])

    @task
    def create_style_guide(self) -> Task:
        return Task(config=self.tasks_config["create_style_guide"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
