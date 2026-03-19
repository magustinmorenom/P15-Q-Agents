"""WebSocket push tool for real-time dashboard updates."""

import asyncio

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class WebSocketPushInput(BaseModel):
    event_type: str = Field(description="Event type: agent_update, alert, message_trace, pipeline_status")
    data: dict = Field(description="Event data to broadcast to dashboard")


class WebSocketPushTool(BaseTool):
    name: str = "websocket_push"
    description: str = "Push real-time updates to the Mission Control dashboard via WebSocket."
    args_schema: type[BaseModel] = WebSocketPushInput

    def _run(self, event_type: str, data: dict) -> str:
        try:
            from src.infrastructure.websocket.manager import ws_manager

            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.ensure_future(ws_manager.broadcast(event_type, data))
                return f"Broadcast queued: {event_type} ({ws_manager.active_connections} clients)"
            else:
                loop.run_until_complete(ws_manager.broadcast(event_type, data))
                return f"Broadcast sent: {event_type} ({ws_manager.active_connections} clients)"
        except Exception as e:
            return f"WebSocket push error: {e}"
