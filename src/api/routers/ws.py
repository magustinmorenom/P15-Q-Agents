"""WebSocket endpoint for Mission Control dashboard."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from src.infrastructure.websocket.manager import ws_manager

router = APIRouter()


@router.websocket("/ws/dashboard")
async def dashboard_websocket(websocket: WebSocket):
    """WebSocket connection for real-time dashboard updates.

    Events pushed to clients:
    - agent_update: Agent state changes
    - alert: New alerts
    - message_trace: Inter-agent messages
    - pipeline_status: Pipeline phase changes
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, receive client messages
            data = await websocket.receive_text()
            # Handle client commands (e.g., pause agent, escalate)
            if data.startswith("cmd:"):
                cmd = data[4:]
                await websocket.send_text(f"ack:{cmd}")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
