"""WebSocket connection manager for Mission Control dashboard."""

import json
from typing import Any

from fastapi import WebSocket


class ConnectionManager:
    """Manages WebSocket connections for the Mission Control dashboard."""

    def __init__(self):
        self._connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self._connections.remove(websocket)

    async def broadcast(self, event_type: str, data: Any) -> None:
        """Broadcast an event to all connected dashboard clients."""
        message = json.dumps({"type": event_type, "data": data})
        disconnected = []
        for ws in self._connections:
            try:
                await ws.send_text(message)
            except Exception:
                disconnected.append(ws)
        for ws in disconnected:
            self._connections.remove(ws)

    async def send_agent_update(self, agent_data: dict) -> None:
        await self.broadcast("agent_update", agent_data)

    async def send_alert(self, alert_data: dict) -> None:
        await self.broadcast("alert", alert_data)

    async def send_message_trace(self, trace_data: dict) -> None:
        await self.broadcast("message_trace", trace_data)

    async def send_pipeline_chat(self, chat_data: dict) -> None:
        await self.broadcast("pipeline_chat", chat_data)

    @property
    def active_connections(self) -> int:
        return len(self._connections)


# Singleton
ws_manager = ConnectionManager()
