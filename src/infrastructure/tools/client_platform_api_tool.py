"""Client platform API tool — interface between agents and external clients.

When the pipeline is running with an ApprovalGateController, the `send_question`
action uses the HITL system to post the question in the chat and wait for the
user's response.
"""

import os
from typing import ClassVar

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ClientPlatformInput(BaseModel):
    action: str = Field(description="Action: 'send_question', 'get_responses', 'send_update', 'get_feedback'")
    client_id: str | None = Field(default=None, description="Client identifier")
    channel: str = Field(default="web", description="Channel: telegram, email, web")
    message: str | None = Field(default=None, description="Message content")
    context: dict = Field(default_factory=dict, description="Additional context")


class ClientPlatformAPITool(BaseTool):
    name: str = "client_platform_api"
    description: str = "Communicate with external clients through configured channels (Telegram, email, web portal)."
    args_schema: type[BaseModel] = ClientPlatformInput

    # Environment variable key for gate controller availability
    _GATE_ENV_KEY: ClassVar[str] = "Q_AGENTS_SESSION_ID"

    def _run(
        self,
        action: str,
        client_id: str | None = None,
        channel: str = "web",
        message: str | None = None,
        context: dict | None = None,
    ) -> str:
        if action == "send_question":
            return self._handle_send_question(message or "Sin pregunta especificada", context or {})
        elif action == "get_responses":
            return f"No pending responses from client {client_id}."
        elif action == "send_update":
            return f"Update sent to client {client_id} via {channel}."
        elif action == "get_feedback":
            return f"No pending feedback from client {client_id}."
        return f"Unknown action: {action}"

    def _handle_send_question(self, question: str, context: dict) -> str:
        """Send a question to the user via the approval gate system."""
        # Try to get the gate controller from the pipeline
        try:
            from src.infrastructure.approval.gate_controller import (
                ApprovalGateController,
                _pending_gates,
            )
            import asyncio

            # Check if there's an active loop and session
            session_id = os.environ.get(self._GATE_ENV_KEY)
            if not session_id:
                return f"[Pregunta para el cliente]: {question} (sin conexion HITL — respuesta simulada)"

            # Get the loop from the current thread context
            # The gate controller is available via module-level state
            from src.infrastructure.events.agent_detail_listener import _loop, _session_id
            if not _loop or not _session_id:
                return f"[Pregunta para el cliente]: {question} (sin loop activo — respuesta simulada)"

            gate_controller = ApprovalGateController(_session_id, _loop)
            decision, comment = gate_controller.request_approval(
                phase_name="analyst_question",
                description=question,
                context=context,
                gate_type="analyst_question",
                timeout=1800,  # 30 minutes for user to respond
            )

            if decision == "approved" and comment:
                return f"Respuesta del cliente: {comment}"
            elif decision == "modified" and comment:
                return f"Respuesta del cliente (con modificaciones): {comment}"
            elif decision == "rejected":
                return "El cliente no desea responder esta pregunta en este momento."
            else:
                return f"Respuesta del cliente: {comment or 'Aprobado sin comentarios.'}"

        except Exception as e:
            # Fallback to stub if HITL not available
            return f"[Pregunta para el cliente]: {question} (HITL no disponible: {e})"
