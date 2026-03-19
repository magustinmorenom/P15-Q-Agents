"""Agent #001 — Mission Control.

Centro neuralgico de observabilidad y control.
Monitorea estado de agentes, traza mensajes, detecta anomalias,
y escala alertas en tiempo real.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.agent_registry_tool import AgentRegistryTool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.directory_read_tool import DirectoryReadTool
from src.infrastructure.tools.file_read_tool import FileReadTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.websocket_push_tool import WebSocketPushTool


@CrewBase
class MissionControlCrew:
    """Agent #001 — Mission Control"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def mission_control(self) -> Agent:
        return Agent(
            config=self.agents_config["mission_control"],
            llm=get_sonnet_llm(),
            tools=[
                FileReadTool(),
                DirectoryReadTool(),
                MessageBusTool(),
                ContextManagerAPITool(),
                WebSocketPushTool(),
                AgentRegistryTool(),
            ],
            max_iter=10,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def monitor_agents(self) -> Task:
        return Task(config=self.tasks_config["monitor_agents"])

    @task
    def trace_messages(self) -> Task:
        return Task(config=self.tasks_config["trace_messages"])

    @task
    def generate_alerts(self) -> Task:
        return Task(config=self.tasks_config["generate_alerts"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
