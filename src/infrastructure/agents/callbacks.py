"""AgentCallbacks — replaces crewai_event_bus for real-time reporting.

Dual-path: full content → ExecutionLogger (DB), truncated → WebSocket.
Bridges sync agent thread → async event loop via run_coroutine_threadsafe().
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from src.infrastructure.logging.execution_logger import ExecutionLogger
    from src.infrastructure.websocket.manager import WebSocketManager

logger = logging.getLogger(__name__)

_TRUNCATE_SHORT = 2_000
_TRUNCATE_LONG = 3_000


def _trunc(text: Any, limit: int = _TRUNCATE_SHORT) -> str:
    s = str(text) if text else ""
    return s[:limit] + ("\u2026" if len(s) > limit else "")


def _full(text: Any) -> str:
    return str(text) if text else ""


class AgentCallbacks:
    """Real-time reporting for a single agent execution.

    Replaces the CrewAI event bus listener. Each agent gets its own instance
    with agent_id pre-bound.
    """

    def __init__(
        self,
        agent_id: str,
        session_id: str,
        loop: asyncio.AbstractEventLoop,
        ws_manager: WebSocketManager,
        execution_logger: ExecutionLogger | None = None,
    ):
        self.agent_id = agent_id
        self.session_id = session_id
        self.loop = loop
        self.ws_manager = ws_manager
        self.execution_logger = execution_logger
        self._total_input_tokens = 0
        self._total_output_tokens = 0

    # ── Broadcasting ────────────────────────────────────────────────────

    def _broadcast(self, payload: dict) -> None:
        """Thread-safe broadcast to the async event loop."""
        payload["session_id"] = self.session_id
        payload["agent_id"] = self.agent_id
        payload["timestamp"] = datetime.now(timezone.utc).isoformat()
        try:
            asyncio.run_coroutine_threadsafe(
                self.ws_manager.broadcast("agent_detail", payload), self.loop,
            )
        except Exception:
            logger.debug("agent_detail broadcast failed", exc_info=True)

    def _log_full(self, event_type: str, content: str, metadata: dict | None = None) -> None:
        """Log full content to ExecutionLogger (no truncation)."""
        if not self.execution_logger:
            return
        try:
            self.execution_logger.log(
                event_type, agent_id=self.agent_id, content=content, metadata=metadata,
            )
        except Exception:
            logger.debug("ExecutionLogger failed", exc_info=True)

    # ── LLM events ─────────────────────────────────────────────────────

    def on_llm_start(self, iteration: int) -> None:
        self._broadcast({
            "step_type": "thinking",
            "iteration": iteration,
        })

    def on_llm_complete(self, response: Any) -> None:
        """Extract token usage and broadcast."""
        usage = getattr(response, "usage", None)
        if usage:
            self._total_input_tokens += getattr(usage, "input_tokens", 0)
            self._total_output_tokens += getattr(usage, "output_tokens", 0)

        # Extract text preview from response
        text_parts = []
        for block in getattr(response, "content", []):
            if hasattr(block, "text"):
                text_parts.append(block.text)
        full_text = "\n".join(text_parts)

        self._broadcast({
            "step_type": "llm_response",
            "response_preview": _trunc(full_text, _TRUNCATE_LONG),
            "has_full_content": len(full_text) > _TRUNCATE_LONG,
        })
        self._log_full("llm_call", full_text)

    # ── Tool events ────────────────────────────────────────────────────

    def on_tool_start(self, tool_name: str, tool_input: Any) -> None:
        full_args = _full(tool_input)
        self._broadcast({
            "step_type": "tool_start",
            "tool_name": tool_name,
            "tool_args": _trunc(full_args, _TRUNCATE_SHORT),
            "has_full_content": len(full_args) > _TRUNCATE_SHORT,
        })
        self._log_full("tool_call", full_args, {"tool_name": tool_name})

    def on_tool_complete(self, tool_name: str, result: Any) -> None:
        full_output = _full(result)
        self._broadcast({
            "step_type": "tool_done",
            "tool_name": tool_name,
            "output": _trunc(full_output, _TRUNCATE_LONG),
            "has_full_content": len(full_output) > _TRUNCATE_LONG,
        })
        self._log_full("tool_result", full_output, {"tool_name": tool_name})

    # ── Task events ────────────────────────────────────────────────────

    def on_task_start(self, task_name: str) -> None:
        self._broadcast({
            "step_type": "task_start",
            "task_name": task_name,
        })
        self._log_full("task_start", task_name)

    def on_task_complete(self, task_name: str, result: str) -> None:
        full_output = _full(result)
        self._broadcast({
            "step_type": "conclusion",
            "output": _trunc(full_output, _TRUNCATE_LONG),
            "has_full_content": len(full_output) > _TRUNCATE_LONG,
        })
        self._log_full("task_complete", full_output)

    # ── Token summary ──────────────────────────────────────────────────

    @property
    def total_input_tokens(self) -> int:
        return self._total_input_tokens

    @property
    def total_output_tokens(self) -> int:
        return self._total_output_tokens
