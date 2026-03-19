"""Agent #018 — Code Reviewer.

Revisor de calidad. Evalua PRs contra estandares, arquitectura,
seguridad, performance, coverage y specs. Feedback accionable
con archivo:linea.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.git_tool import GitTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class CodeReviewerCrew:
    """Agent #018 — Code Reviewer"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def code_reviewer(self) -> Agent:
        return Agent(
            config=self.agents_config["code_reviewer"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                GitTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=8,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def review_pr(self) -> Task:
        return Task(config=self.tasks_config["review_pr"])

    @task
    def provide_feedback(self) -> Task:
        return Task(config=self.tasks_config["provide_feedback"])

    @task
    def make_decision(self) -> Task:
        return Task(config=self.tasks_config["make_decision"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
