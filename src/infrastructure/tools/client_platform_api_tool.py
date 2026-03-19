"""Client platform API tool — interface between agents and external clients."""

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ClientPlatformInput(BaseModel):
    action: str = Field(description="Action: 'send_question', 'get_responses', 'send_update', 'get_feedback'")
    client_id: str | None = Field(default=None, description="Client identifier")
    channel: str = Field(default="telegram", description="Channel: telegram, email, web")
    message: str | None = Field(default=None, description="Message content")
    context: dict = Field(default_factory=dict, description="Additional context")


class ClientPlatformAPITool(BaseTool):
    name: str = "client_platform_api"
    description: str = "Communicate with external clients through configured channels (Telegram, email, web portal)."
    args_schema: type[BaseModel] = ClientPlatformInput

    def _run(
        self,
        action: str,
        client_id: str | None = None,
        channel: str = "telegram",
        message: str | None = None,
        context: dict | None = None,
    ) -> str:
        # Stub implementation — routes to the appropriate channel tool
        if action == "send_question":
            return f"Question queued for client {client_id} via {channel}: {message}"
        elif action == "get_responses":
            return f"No pending responses from client {client_id}."
        elif action == "send_update":
            return f"Update sent to client {client_id} via {channel}."
        elif action == "get_feedback":
            return f"No pending feedback from client {client_id}."
        return f"Unknown action: {action}"
