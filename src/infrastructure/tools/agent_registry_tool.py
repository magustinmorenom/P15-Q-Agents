"""Agent registry tool — query agent states."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class AgentRegistryInput(BaseModel):
    action: str = Field(description="Action: 'get', 'list', 'by_status', 'by_layer'")
    agent_id: str | None = Field(default=None, description="Agent ID for 'get' action")
    status: str | None = Field(default=None, description="Status filter for 'by_status'")
    layer: str | None = Field(default=None, description="Layer filter for 'by_layer'")


class AgentRegistryTool(BaseTool):
    name: str = "agent_registry"
    description: str = "Query the agent registry for agent states, statuses, and layer information."
    args_schema: type[BaseModel] = AgentRegistryInput

    def _run(
        self,
        action: str,
        agent_id: str | None = None,
        status: str | None = None,
        layer: str | None = None,
    ) -> str:
        # Sync DB query fallback
        try:
            from sqlalchemy import create_engine, text

            from src.api.config import get_settings

            settings = get_settings()
            sync_url = settings.database_url.replace("+asyncpg", "")
            engine = create_engine(sync_url)

            with engine.connect() as conn:
                if action == "get" and agent_id:
                    result = conn.execute(
                        text("SELECT * FROM agent_states WHERE agent_id = :id"),
                        {"id": agent_id},
                    )
                elif action == "by_status" and status:
                    result = conn.execute(
                        text("SELECT * FROM agent_states WHERE status = :status"),
                        {"status": status},
                    )
                elif action == "by_layer" and layer:
                    result = conn.execute(
                        text("SELECT * FROM agent_states WHERE layer = :layer"),
                        {"layer": layer},
                    )
                else:  # list all
                    result = conn.execute(text("SELECT * FROM agent_states ORDER BY agent_id"))

                rows = result.fetchall()
                if not rows:
                    return "No agents found."
                lines = []
                for row in rows:
                    lines.append(
                        f"{row.agent_id} | {row.agent_name} | {row.layer} | "
                        f"Status: {row.status} | Tasks: {row.tasks_completed}"
                    )
                return "\n".join(lines)
        except Exception as e:
            return f"Error querying registry: {e}"
