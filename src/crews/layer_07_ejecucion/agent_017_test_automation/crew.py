"""Agent #017 — Test Automation.

QA automatizado. Genera y ejecuta tests en 3 niveles:
unit, integration, E2E con Playwright. Trabaja desde los ACs del PO.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.code_interpreter_tool import CodeInterpreterTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.playwright_tool import PlaywrightTool


@CrewBase
class TestAutomationCrew:
    """Agent #017 — Test Automation"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def test_automation(self) -> Agent:
        return Agent(
            config=self.agents_config["test_automation"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                CodeInterpreterTool(),
                PlaywrightTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=12,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def generate_tests(self) -> Task:
        return Task(config=self.tasks_config["generate_tests"])

    @task
    def run_regression(self) -> Task:
        return Task(config=self.tasks_config["run_regression"])

    @task
    def report_coverage(self) -> Task:
        return Task(config=self.tasks_config["report_coverage"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
