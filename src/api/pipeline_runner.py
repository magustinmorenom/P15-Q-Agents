"""Pipeline runner — bridges the dashboard chat with QAgentsFlow."""

import asyncio
import os
import threading
import traceback
import logging

logger = logging.getLogger(__name__)
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select, update

from src.infrastructure.database.connection import get_session_factory
from src.infrastructure.database.models import AgentLog, AgentState, ChatMessage, PipelineSession
from src.infrastructure.websocket.manager import ws_manager


# ── Agent state reset ─────────────────────────────────────────────────────


async def reset_agent_states() -> None:
    """Reset all agent states to IDLE — called before pipeline start/resume."""
    factory = get_session_factory()
    async with factory() as db:
        await db.execute(
            update(AgentState).values(status="IDLE", current_task=None)
        )
        await db.commit()
    logger.info("All agent states reset to IDLE")


# ── Pipeline control ────────────────────────────────────────────────────────
# threading.Event for pause/resume between agents (checked in flow._run_agent)
# and a stop flag to abort the pipeline entirely.

_pause_event = threading.Event()
_pause_event.set()  # starts unpaused (set = running)
_stop_flag = threading.Event()  # set = stop requested


class PipelineStopped(Exception):
    """Raised when pipeline is stopped by user."""


def pause_pipeline() -> None:
    """Pause the pipeline — blocks between agent executions."""
    _pause_event.clear()
    logger.info("Pipeline paused")


def resume_pipeline() -> None:
    """Resume a paused pipeline."""
    _pause_event.set()
    logger.info("Pipeline resumed")


def stop_pipeline() -> None:
    """Request pipeline stop — also unpauses so the check can proceed."""
    _stop_flag.set()
    _pause_event.set()  # unblock if paused so it can see the stop flag
    logger.info("Pipeline stop requested")


def check_pipeline_control() -> None:
    """Called before each agent execution. Blocks if paused, raises if stopped."""
    _pause_event.wait()
    if _stop_flag.is_set():
        raise PipelineStopped("Pipeline detenido por el usuario")


# ── DB helpers ──────────────────────────────────────────────────────────────


async def _add_chat_message(
    session_id: str, role: str, content: str, agent_id: str | None = None,
) -> dict:
    """Persist a chat message and broadcast via WebSocket."""
    factory = get_session_factory()
    async with factory() as db:
        msg = ChatMessage(
            session_id=session_id, role=role, content=content, agent_id=agent_id,
        )
        db.add(msg)
        await db.commit()
        await db.refresh(msg)
        msg_data = _msg_dict(msg)

    await ws_manager.send_pipeline_chat({"session_id": session_id, "message": msg_data})
    return msg_data


async def _set_agent_status(
    agent_id: str, status: str, current_task: str | None = None,
) -> None:
    """Update an agent's status and current_task in the DB + broadcast."""
    now = datetime.now(timezone.utc)
    factory = get_session_factory()
    async with factory() as db:
        values: dict = {"status": status, "last_heartbeat": now}
        if current_task is not None:
            values["current_task"] = current_task
        if status == "ACTIVE":
            values["started_at"] = now
        if status in ("IDLE", "COMPLETED"):
            values["current_task"] = None
        await db.execute(
            update(AgentState).where(AgentState.agent_id == agent_id).values(**values)
        )
        await db.commit()

    await ws_manager.send_agent_update({
        "agent_id": agent_id, "status": status, "task": current_task,
        "heartbeat": now.isoformat(),
    })


async def _add_agent_log(
    session_id: str, agent_id: str, prompt_summary: str,
    input_tokens: int, output_tokens: int, duration_ms: int, model: str,
) -> None:
    """Persist an LLM call log and broadcast via WebSocket."""
    factory = get_session_factory()
    async with factory() as db:
        log = AgentLog(
            session_id=session_id, agent_id=agent_id,
            event_type="llm_call", prompt_summary=prompt_summary,
            input_tokens=input_tokens, output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            duration_ms=duration_ms, model=model,
        )
        db.add(log)
        await db.commit()
        await db.refresh(log)
        log_data = {
            "id": log.id, "session_id": log.session_id, "agent_id": log.agent_id,
            "event_type": log.event_type, "prompt_summary": log.prompt_summary,
            "input_tokens": log.input_tokens, "output_tokens": log.output_tokens,
            "total_tokens": log.total_tokens, "duration_ms": log.duration_ms,
            "model": log.model,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        }

    await ws_manager.broadcast("agent_log", log_data)


async def _increment_tasks_completed(agent_id: str) -> None:
    factory = get_session_factory()
    async with factory() as db:
        result = await db.execute(
            select(AgentState).where(AgentState.agent_id == agent_id)
        )
        agent = result.scalar_one_or_none()
        if agent:
            agent.tasks_completed += 1
            await db.commit()


async def _update_session_status(session_id: str, status: str) -> None:
    factory = get_session_factory()
    async with factory() as db:
        await db.execute(
            update(PipelineSession)
            .where(PipelineSession.session_id == session_id)
            .values(status=status)
        )
        await db.commit()


# ── Requirement preparation ────────────────────────────────────────────────


async def _prepare_requirements(session_id: str, root_folder: str) -> str:
    factory = get_session_factory()
    async with factory() as db:
        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .where(ChatMessage.attachment_content.isnot(None))
            .order_by(ChatMessage.created_at.asc())
        )
        attachment_msgs = result.scalars().all()

    req_dir = Path(root_folder) / "context" / "requirements"
    req_dir.mkdir(parents=True, exist_ok=True)

    combined = []
    for msg in attachment_msgs:
        filename = msg.attachment_filename or "requirement.md"
        (req_dir / filename).write_text(msg.attachment_content, encoding="utf-8")
        combined.append(msg.attachment_content)

    async with factory() as db:
        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .where(ChatMessage.role == "user")
            .where(ChatMessage.attachment_content.is_(None))
            .order_by(ChatMessage.created_at.asc())
        )
        text_msgs = result.scalars().all()

    for msg in text_msgs:
        combined.append(msg.content)

    brief = "\n\n---\n\n".join(combined)
    (req_dir / "_project_brief.md").write_text(brief, encoding="utf-8")
    return brief


# ── Dict helpers ───────────────────────────────────────────────────────────


def _msg_dict(msg: ChatMessage) -> dict:
    return {
        "id": msg.id, "session_id": msg.session_id, "role": msg.role,
        "agent_id": msg.agent_id, "content": msg.content,
        "attachment_filename": msg.attachment_filename,
        "attachment_content": msg.attachment_content,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
    }


# ── Thread-safe reporter ──────────────────────────────────────────────────


class _PhaseReporter:
    """Thread-safe reporter that pushes messages to the async event loop.

    Agent modules run synchronously (blocking). We run them in a thread via
    asyncio.to_thread(). This reporter bridges sync thread → async loop
    using run_coroutine_threadsafe().
    """

    def __init__(self, session_id: str, loop: asyncio.AbstractEventLoop, execution_logger=None):
        self.session_id = session_id
        self.loop = loop
        self.execution_logger = execution_logger

    def _run(self, coro):
        """Submit a coroutine to the event loop from a worker thread."""
        future = asyncio.run_coroutine_threadsafe(coro, self.loop)
        return future.result(timeout=30)

    def phase(self, name: str, description: str):
        self._run(_add_chat_message(self.session_id, "system", f"\u25b6 Fase: {name} \u2014 {description}"))
        if self.execution_logger:
            self.execution_logger.log("phase_start", phase_name=name, content=description)

    def agent_start(self, agent_id: str, task: str):
        self._run(_set_agent_status(agent_id, "ACTIVE", task))
        self._run(_add_chat_message(self.session_id, "agent", f"Iniciando: {task}", agent_id))
        if self.execution_logger:
            self.execution_logger.log("crew_start", agent_id=agent_id, content=task)

    def agent_done(self, agent_id: str, summary: str):
        self._run(_increment_tasks_completed(agent_id))
        self._run(_set_agent_status(agent_id, "IDLE"))
        self._run(_add_chat_message(self.session_id, "agent", summary, agent_id))
        if self.execution_logger:
            self.execution_logger.log("crew_complete", agent_id=agent_id, content=summary)

    def agent_error(self, agent_id: str, error: str):
        self._run(_set_agent_status(agent_id, "ERROR", f"Error: {error[:100]}"))
        self._run(_add_chat_message(self.session_id, "agent", f"Error: {error}", agent_id))
        if self.execution_logger:
            self.execution_logger.log("crew_error", agent_id=agent_id, content=error)

    def llm_event(
        self, agent_id: str, prompt_summary: str,
        input_tokens: int, output_tokens: int, duration_ms: int, model: str,
    ):
        self._run(_add_agent_log(
            self.session_id, agent_id, prompt_summary,
            input_tokens, output_tokens, duration_ms, model,
        ))
        if self.execution_logger:
            self.execution_logger.log(
                "llm_call", agent_id=agent_id,
                content=prompt_summary,
                metadata={
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "duration_ms": duration_ms,
                    "model": model,
                },
            )


# ── Sync flow runner (called from thread) ─────────────────────────────────


def _run_flow_sync(
    project_name: str,
    project_description: str,
    root_folder: str,
    session_id: str,
    loop: asyncio.AbstractEventLoop,
    pipeline_mode: str = "normal",
    resume_from: tuple[str, int] | None = None,
):
    """Run QAgentsFlow synchronously in a worker thread."""
    from src.flow import QAgentsFlow
    from src.infrastructure.checkpoint.manager import CheckpointManager
    from src.infrastructure.logging.execution_logger import ExecutionLogger
    from src.infrastructure.agents.callbacks import AgentCallbacks

    # Reset control flags for this run
    _pause_event.set()   # unpaused
    _stop_flag.clear()   # not stopped

    # Ensure project dir exists (but do NOT chdir — it's process-global
    # and would break uvicorn's reload watcher).
    os.makedirs(root_folder, exist_ok=True)

    # Set env for FileWriterTool and ClientPlatformAPITool HITL
    os.environ["Q_AGENTS_PROJECT_ROOT"] = root_folder
    os.environ["Q_AGENTS_SESSION_ID"] = session_id

    # Create infrastructure managers
    checkpoint_mgr = CheckpointManager(session_id, loop)
    exec_logger = ExecutionLogger(session_id, loop)

    # If resuming, restore flow state from checkpoint
    flow = QAgentsFlow()
    if resume_from:
        saved_state = checkpoint_mgr.get_flow_state_dict()
        if saved_state:
            from src.state import FlowState
            flow.state = FlowState(**saved_state)
        flow.resume_from = resume_from

    flow.state.project_name = project_name
    flow.state.project_description = project_description
    flow.state.root_folder = root_folder
    flow.state.pipeline_mode = pipeline_mode

    # Inject managers
    flow.checkpoint_manager = checkpoint_mgr
    flow.execution_logger = exec_logger
    flow.reporter = _PhaseReporter(session_id, loop, exec_logger)

    # Import here to avoid circular — only create if not mock mode
    if pipeline_mode != "mock":
        from src.infrastructure.approval.gate_controller import ApprovalGateController
        flow.gate_controller = ApprovalGateController(session_id, loop)

    # Set up callbacks factory for real-time agent detail reporting
    def make_callbacks(agent_id: str) -> AgentCallbacks:
        return AgentCallbacks(
            agent_id=agent_id,
            session_id=session_id,
            loop=loop,
            ws_manager=ws_manager,
            execution_logger=exec_logger,
        )

    flow.set_callbacks_factory(make_callbacks)

    try:
        result = flow.kickoff()
        return result
    except Exception:
        # On crash, save a failed checkpoint before propagating
        try:
            checkpoint_mgr.save_checkpoint(
                flow.state.current_phase, -1, flow.state.model_dump(), status="failed",
            )
            exec_logger.log("pipeline_error", content=traceback.format_exc())
        except Exception:
            logger.debug("Failed to save crash checkpoint", exc_info=True)
        raise


# ── Main entry point ───────────────────────────────────────────────────────


async def run_pipeline(
    session_id: str,
    pipeline_mode: str = "normal",
    resume_from: tuple[str, int] | None = None,
) -> None:
    """Async entry point — called from the FastAPI endpoint as a background task."""
    # Reset all agent states to IDLE before starting/resuming
    await reset_agent_states()

    factory = get_session_factory()
    async with factory() as db:
        result = await db.execute(
            select(PipelineSession).where(PipelineSession.session_id == session_id)
        )
        ps = result.scalar_one_or_none()
        if not ps:
            return
        project_name = ps.project_name
        root_folder = ps.root_folder

    await _add_chat_message(session_id, "system", "Preparando requerimientos del proyecto...")
    project_description = await _prepare_requirements(session_id, root_folder)

    mode_label = {"normal": "Normal", "dry_run": "Dry-Run (LLM barato)", "mock": "Mock (sin LLM)"}
    await _add_chat_message(
        session_id, "system",
        f"Requerimientos guardados. Iniciando pipeline de 9 fases con 27 agentes... [Modo: {mode_label.get(pipeline_mode, pipeline_mode)}]",
    )

    # Get the running loop BEFORE spawning the thread
    loop = asyncio.get_running_loop()

    try:
        # Agent modules are blocking/sync — run in a thread pool.
        await asyncio.to_thread(
            _run_flow_sync, project_name, project_description, root_folder,
            session_id, loop, pipeline_mode, resume_from,
        )
        await _add_chat_message(session_id, "system", "Pipeline completado exitosamente.")
        await _update_session_status(session_id, "completed")
    except PipelineStopped:
        await _add_chat_message(session_id, "system", "Pipeline detenido por el usuario.")
        await _update_session_status(session_id, "stopped")
    except Exception as e:
        tb = traceback.format_exc()
        await _add_chat_message(session_id, "system", f"Pipeline fall\u00f3: {e}\n{tb}")
        await _update_session_status(session_id, "error")
