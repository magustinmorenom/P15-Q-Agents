"""CrewAI event bus listener → WebSocket broadcast for agent detail panel.

Captures 8 CrewAI event types and forwards them as ``agent_detail`` WS messages
so the frontend can render a real-time activity stream per agent.

Dual-path: full content → ExecutionLogger (DB), truncated → WebSocket.

Public API:
    activate(session_id, loop, execution_logger=None)
    deactivate()
    register_agent_mapping(our_id, crewai_role)
"""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from functools import wraps
from typing import TYPE_CHECKING, Any, Callable

from crewai.events.event_bus import crewai_event_bus
from crewai.events.types.agent_events import AgentExecutionStartedEvent
from crewai.events.types.reasoning_events import AgentReasoningCompletedEvent
from crewai.events.types.tool_usage_events import (
    ToolUsageStartedEvent,
    ToolUsageFinishedEvent,
    ToolUsageErrorEvent,
)
from crewai.events.types.llm_events import LLMCallCompletedEvent
from crewai.events.types.task_events import (
    TaskCompletedEvent,
    TaskFailedEvent,
)

from src.infrastructure.websocket.manager import ws_manager

if TYPE_CHECKING:
    from src.infrastructure.logging.execution_logger import ExecutionLogger

logger = logging.getLogger(__name__)

# ── Module state ────────────────────────────────────────────────────────────

_session_id: str | None = None
_loop: asyncio.AbstractEventLoop | None = None
_execution_logger: ExecutionLogger | None = None
_role_to_agent: dict[str, str] = {}
_handlers: list[tuple[type, Callable]] = []

_TRUNCATE_SHORT = 2_000
_TRUNCATE_LONG = 3_000


# ── Helpers ─────────────────────────────────────────────────────────────────

def _resolve_agent_id(event: Any) -> str | None:
    """Extract agent_id from a CrewAI event via the role→id mapping."""
    role = getattr(event, "agent_role", None) or getattr(event, "role", None)
    if not role:
        agent_obj = getattr(event, "agent", None)
        if agent_obj:
            role = getattr(agent_obj, "role", None)
    if not role:
        return None
    # Try exact match first, then substring match
    if role in _role_to_agent:
        return _role_to_agent[role]
    for registered_role, agent_id in _role_to_agent.items():
        if registered_role in role or role in registered_role:
            return agent_id
    return None


def _trunc(text: Any, limit: int = _TRUNCATE_SHORT) -> str:
    s = str(text) if text else ""
    return s[:limit] + ("…" if len(s) > limit else "")


def _full(text: Any) -> str:
    """Return full string without truncation."""
    return str(text) if text else ""


def _broadcast(payload: dict) -> None:
    """Thread-safe broadcast to the async event loop."""
    if not _loop or not _session_id:
        return
    payload["session_id"] = _session_id
    payload["timestamp"] = datetime.now(timezone.utc).isoformat()
    try:
        asyncio.run_coroutine_threadsafe(
            ws_manager.broadcast("agent_detail", payload), _loop,
        )
    except Exception:
        logger.debug("agent_detail broadcast failed", exc_info=True)


def _log_full(event_type: str, agent_id: str | None, content: str, metadata: dict | None = None) -> None:
    """Log full content to ExecutionLogger (no truncation)."""
    if not _execution_logger or not agent_id:
        return
    try:
        _execution_logger.log(event_type, agent_id=agent_id, content=content, metadata=metadata)
    except Exception:
        logger.debug("ExecutionLogger failed", exc_info=True)


def _safe(fn: Callable) -> Callable:
    """Wrap handler so exceptions never propagate to CrewAI's thread."""
    @wraps(fn)
    def wrapper(source, event):
        try:
            return fn(source, event)
        except Exception:
            logger.debug("agent_detail handler %s failed", fn.__name__, exc_info=True)
    return wrapper


# ── Event handlers ──────────────────────────────────────────────────────────

@_safe
def _on_agent_execution_started(source, event: AgentExecutionStartedEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    full_prompt = _full(getattr(event, "task_prompt", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "thinking",
        "task_prompt": _trunc(full_prompt, _TRUNCATE_SHORT),
        "has_full_content": len(full_prompt) > _TRUNCATE_SHORT,
    })
    _log_full("agent_thinking", agent_id, full_prompt)


@_safe
def _on_agent_reasoning_completed(source, event: AgentReasoningCompletedEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    full_plan = _full(getattr(event, "plan", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "reasoning",
        "plan": _trunc(full_plan, _TRUNCATE_LONG),
        "has_full_content": len(full_plan) > _TRUNCATE_LONG,
    })
    _log_full("agent_reasoning", agent_id, full_plan)


@_safe
def _on_tool_usage_started(source, event: ToolUsageStartedEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    tool_name = str(getattr(event, "tool_name", ""))
    full_args = _full(getattr(event, "tool_args", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "tool_start",
        "tool_name": tool_name,
        "tool_args": _trunc(full_args, _TRUNCATE_SHORT),
        "has_full_content": len(full_args) > _TRUNCATE_SHORT,
    })
    _log_full("tool_call", agent_id, full_args, {"tool_name": tool_name})


@_safe
def _on_tool_usage_finished(source, event: ToolUsageFinishedEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    tool_name = str(getattr(event, "tool_name", ""))
    full_output = _full(getattr(event, "output", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "tool_done",
        "tool_name": tool_name,
        "output": _trunc(full_output, _TRUNCATE_LONG),
        "has_full_content": len(full_output) > _TRUNCATE_LONG,
    })
    _log_full("tool_result", agent_id, full_output, {"tool_name": tool_name})


@_safe
def _on_tool_usage_error(source, event: ToolUsageErrorEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    tool_name = str(getattr(event, "tool_name", ""))
    full_error = _full(getattr(event, "error", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "tool_error",
        "tool_name": tool_name,
        "error": _trunc(full_error, _TRUNCATE_LONG),
        "has_full_content": len(full_error) > _TRUNCATE_LONG,
    })
    _log_full("tool_error", agent_id, full_error, {"tool_name": tool_name})


@_safe
def _on_llm_call_completed(source, event: LLMCallCompletedEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    full_response = _full(getattr(event, "response", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "llm_response",
        "response_preview": _trunc(full_response, _TRUNCATE_LONG),
        "has_full_content": len(full_response) > _TRUNCATE_LONG,
    })
    _log_full("llm_call", agent_id, full_response)


@_safe
def _on_task_completed(source, event: TaskCompletedEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    full_output = _full(getattr(event, "output", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "conclusion",
        "output": _trunc(full_output, _TRUNCATE_LONG),
        "has_full_content": len(full_output) > _TRUNCATE_LONG,
    })
    _log_full("task_complete", agent_id, full_output)


@_safe
def _on_task_failed(source, event: TaskFailedEvent):
    agent_id = _resolve_agent_id(event)
    if not agent_id:
        return
    full_error = _full(getattr(event, "error", ""))
    _broadcast({
        "agent_id": agent_id,
        "step_type": "task_error",
        "error": _trunc(full_error, _TRUNCATE_LONG),
        "has_full_content": len(full_error) > _TRUNCATE_LONG,
    })
    _log_full("task_error", agent_id, full_error)


# ── Public API ──────────────────────────────────────────────────────────────

_EVENT_MAP: list[tuple[type, Callable]] = [
    (AgentExecutionStartedEvent, _on_agent_execution_started),
    (AgentReasoningCompletedEvent, _on_agent_reasoning_completed),
    (ToolUsageStartedEvent, _on_tool_usage_started),
    (ToolUsageFinishedEvent, _on_tool_usage_finished),
    (ToolUsageErrorEvent, _on_tool_usage_error),
    (LLMCallCompletedEvent, _on_llm_call_completed),
    (TaskCompletedEvent, _on_task_completed),
    (TaskFailedEvent, _on_task_failed),
]


def register_agent_mapping(our_id: str, crewai_role: str) -> None:
    """Map a CrewAI agent role string to our internal agent_id."""
    _role_to_agent[crewai_role] = our_id
    logger.debug("Registered mapping: %r → %s", crewai_role, our_id)


def activate(session_id: str, loop: asyncio.AbstractEventLoop, execution_logger: ExecutionLogger | None = None) -> None:
    """Register all event handlers on the CrewAI event bus."""
    global _session_id, _loop, _execution_logger
    _session_id = session_id
    _loop = loop
    _execution_logger = execution_logger
    _role_to_agent.clear()
    _handlers.clear()

    for event_cls, handler_fn in _EVENT_MAP:
        crewai_event_bus.on(event_cls)(handler_fn)
        _handlers.append((event_cls, handler_fn))

    logger.info("agent_detail_listener activated for session %s", session_id)


def deactivate() -> None:
    """Unregister all event handlers from the CrewAI event bus."""
    global _session_id, _loop, _execution_logger
    for event_cls, handler_fn in _handlers:
        try:
            crewai_event_bus.off(event_cls, handler_fn)
        except Exception:
            logger.debug("Failed to unregister handler for %s", event_cls, exc_info=True)
    _handlers.clear()
    _role_to_agent.clear()
    _session_id = None
    _loop = None
    _execution_logger = None
    logger.info("agent_detail_listener deactivated")
