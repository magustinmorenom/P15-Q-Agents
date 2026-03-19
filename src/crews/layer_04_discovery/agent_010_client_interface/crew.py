"""Agent #010 — Client Interface.

Intermediario de comunicacion con el cliente.
Gestiona rate limiting, seleccion de canal, cola de prioridad,
parseo de respuestas. NO genera contenido propio.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from src.infrastructure.llm_config import get_sonnet_llm
from src.infrastructure.tools.client_platform_api_tool import ClientPlatformAPITool
from src.infrastructure.tools.context_manager_api_tool import ContextManagerAPITool
from src.infrastructure.tools.email_send_tool import EmailSendTool
from src.infrastructure.tools.message_bus_tool import MessageBusTool
from src.infrastructure.tools.telegram_bot_tool import TelegramBotTool


@CrewBase
class ClientInterfaceCrew:
    """Agent #010 — Client Interface"""

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def client_interface(self) -> Agent:
        return Agent(
            config=self.agents_config["client_interface"],
            llm=get_sonnet_llm(),
            tools=[
                TelegramBotTool(),
                ClientPlatformAPITool(),
                EmailSendTool(),
                MessageBusTool(),
                ContextManagerAPITool(),
            ],
            max_iter=6,
            memory=False,
            verbose=True,
            allow_delegation=False,
        )

    @task
    def route_messages(self) -> Task:
        return Task(config=self.tasks_config["route_messages"])

    @task
    def track_responses(self) -> Task:
        return Task(config=self.tasks_config["track_responses"])

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
