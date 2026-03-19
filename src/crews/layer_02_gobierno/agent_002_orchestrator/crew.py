"""Agent #002 — Orchestrator.

Director de operaciones que asigna tareas, gestiona dependencias,
crea/destruye equipos de modulo, balancea carga, y re-prioriza.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_opus_llm
from src.infrastructure.tools.agent_registry_tool import AgentRegistryTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.dependency_graph_tool import DependencyGraphTool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.task_queue_tool import TaskQueueTool


@CrewBase
class OrchestratorCrew:
    """Agent #002 — Orchestrator"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def orchestrator(self) -> Agent:
        return Agent(
            config=self.agents_config["orchestrator"],
            llm=get_opus_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                MessageBusTool(),
                ContextManagerAPITool(),
                TaskQueueTool(),
                DependencyGraphTool(),
                AgentRegistryTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=True,
        )

    @task
    def schedule_tasks(self) -> Task:
        return Task(config=self.tasks_config["schedule_tasks"])

    @task
    def manage_teams(self) -> Task:
        return Task(config=self.tasks_config["manage_teams"])

    @task
    def balance_load(self) -> Task:
        return Task(config=self.tasks_config["balance_load"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
