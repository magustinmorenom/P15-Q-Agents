"""Agent #016 — Code Generator.

Desarrollador principal. Implementa historias completas fullstack.
Lee TODO el contexto antes de codificar. Genera codigo, corre lint+tests,
crea PR.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.code_interpreter_tool import CodeInterpreterTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.file_writer_tool import FileWriterTool
from src.infrastructure.tools.git_tool import GitTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool


@CrewBase
class CodeGeneratorCrew:
    """Agent #016 — Code Generator"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def code_generator(self) -> Agent:
        return Agent(
            config=self.agents_config["code_generator"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                FileWriterTool(),
                DirectoryReadTool(),
                CodeInterpreterTool(),
                GitTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
            ],
            max_iter=15,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def prepare_context(self) -> Task:
        return Task(config=self.tasks_config["prepare_context"])

    @task
    def implement_story(self) -> Task:
        return Task(config=self.tasks_config["implement_story"])

    @task
    def create_pr(self) -> Task:
        return Task(config=self.tasks_config["create_pr"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
