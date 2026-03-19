"""Agent #023 — Security Agent.

Especialista de seguridad. Escanea codigo, dependencias, secrets,
OWASP Top 10, auth/authz. Poder de bloqueo pre-release.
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
from src.infrastructure.tools.web_search_tool import WebSearchTool


@CrewBase
class SecurityCrew:
    """Agent #023 — Security Agent"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def security(self) -> Agent:
        return Agent(
            config=self.agents_config["security"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                CodeInterpreterTool(),
                GitTool(),
                WebSearchTool(),
                ContextManagerAPITool(),
                MessageBusTool(),
                FileWriterTool(),
            ],
            max_iter=12,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def scan_vulnerabilities(self) -> Task:
        return Task(config=self.tasks_config["scan_vulnerabilities"])

    @task
    def audit_dependencies(self) -> Task:
        return Task(config=self.tasks_config["audit_dependencies"])

    @task
    def audit_secrets(self) -> Task:
        return Task(config=self.tasks_config["audit_secrets"])

    @task
    def generate_security_report(self) -> Task:
        return Task(config=self.tasks_config["generate_security_report"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
