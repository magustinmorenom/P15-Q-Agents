"""Pipeline status and session endpoints."""

import asyncio
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.infrastructure.database.connection import get_session, get_session_factory
from src.infrastructure.database.models import (
    AgentLog, AgentState, Alert, ChatMessage,
    PipelineCheckpoint, PipelineExecutionLog, PipelineSession,
)
from src.infrastructure.websocket.manager import ws_manager

router = APIRouter()

# Store running pipeline tasks to prevent GC from cancelling them
_running_tasks: dict[str, asyncio.Task] = {}


# --- Schemas ---


class SessionCreate(BaseModel):
    project_name: str
    root_folder: str
    permissions: dict = {"bash": True, "filesystem": True}


class SessionResponse(BaseModel):
    session_id: str
    project_name: str
    root_folder: str
    permissions: dict
    status: str
    pipeline_mode: str | None = "normal"
    current_phase: str | None = None
    created_at: str
    started_at: str | None

    class Config:
        from_attributes = True


class MessageCreate(BaseModel):
    content: str
    attachment_filename: str | None = None
    attachment_content: str | None = None


class MessageResponse(BaseModel):
    id: int
    session_id: str
    role: str
    agent_id: str | None
    content: str
    attachment_filename: str | None
    attachment_content: str | None
    created_at: str

    class Config:
        from_attributes = True


class StartPipelineRequest(BaseModel):
    mode: str = "normal"  # normal | dry_run | mock


class ApprovalDecision(BaseModel):
    gate_id: int
    decision: str  # approved | rejected | modified
    comment: str | None = None


# --- Pipeline status (existing) ---


@router.get("/status")
async def pipeline_status(session: AsyncSession = Depends(get_session)):
    """Get overall pipeline status."""
    result = await session.execute(
        select(AgentState.status, func.count()).group_by(AgentState.status)
    )
    status_counts = {row[0]: row[1] for row in result}

    result = await session.execute(
        select(AgentState.agent_id, AgentState.agent_name, AgentState.current_task)
        .where(AgentState.status == "ACTIVE")
    )
    active = [{"id": r[0], "name": r[1], "task": r[2]} for r in result]

    result = await session.execute(
        select(func.count()).where(Alert.resolved == False)  # noqa: E712
    )
    unresolved_alerts = result.scalar() or 0

    return {
        "status_counts": status_counts,
        "active_agents": active,
        "total_agents": 27,
        "unresolved_alerts": unresolved_alerts,
    }


# --- Sessions ---


@router.post("/sessions", response_model=SessionResponse)
async def create_session(data: SessionCreate, db: AsyncSession = Depends(get_session)):
    """Create a new pipeline session."""
    ps = PipelineSession(
        session_id=str(uuid.uuid4()),
        project_name=data.project_name,
        root_folder=data.root_folder,
        permissions=data.permissions,
        status="setup",
    )
    db.add(ps)
    await db.commit()
    await db.refresh(ps)

    # Add system welcome message
    welcome = ChatMessage(
        session_id=ps.session_id,
        role="system",
        content=f"Pipeline '{ps.project_name}' creado. Adjunte archivos .md con requerimientos y luego inicie el pipeline.",
    )
    db.add(welcome)
    await db.commit()

    return _session_to_response(ps)


@router.get("/sessions", response_model=list[SessionResponse])
async def list_sessions(db: AsyncSession = Depends(get_session)):
    """List all pipeline sessions."""
    result = await db.execute(
        select(PipelineSession).order_by(PipelineSession.created_at.desc())
    )
    sessions = result.scalars().all()
    return [_session_to_response(s) for s in sessions]


@router.get("/sessions/{session_id}", response_model=SessionResponse)
async def get_session_detail(session_id: str, db: AsyncSession = Depends(get_session)):
    """Get a specific pipeline session."""
    ps = await _get_session_or_404(session_id, db)
    return _session_to_response(ps)


@router.post("/sessions/{session_id}/start", response_model=SessionResponse)
async def start_pipeline(
    session_id: str,
    body: StartPipelineRequest | None = None,
    db: AsyncSession = Depends(get_session),
):
    """Start the pipeline for a session."""
    from src.api.pipeline_runner import run_pipeline

    ps = await _get_session_or_404(session_id, db)
    if ps.status not in ("setup", "ready"):
        raise HTTPException(400, f"Cannot start pipeline in status '{ps.status}'")

    mode = body.mode if body else "normal"
    if mode not in ("normal", "dry_run", "mock", "gemini"):
        raise HTTPException(400, f"Invalid mode: {mode}")

    ps.status = "running"
    ps.pipeline_mode = mode
    ps.started_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(ps)

    # Add system message
    msg = ChatMessage(
        session_id=ps.session_id,
        role="system",
        content="Pipeline iniciado. Los agentes comenzarán a procesar los requerimientos.",
    )
    db.add(msg)
    await db.commit()
    await db.refresh(msg)

    await ws_manager.send_pipeline_chat({
        "session_id": ps.session_id,
        "message": _message_to_response(msg),
    })

    # Launch the real pipeline in background — store ref to prevent GC
    task = asyncio.create_task(run_pipeline(ps.session_id, pipeline_mode=mode))
    _running_tasks[ps.session_id] = task
    task.add_done_callback(lambda t: _running_tasks.pop(ps.session_id, None))

    return _session_to_response(ps)


@router.post("/sessions/{session_id}/pause", response_model=SessionResponse)
async def pause_pipeline_endpoint(session_id: str, db: AsyncSession = Depends(get_session)):
    """Pause a running pipeline."""
    from src.api.pipeline_runner import pause_pipeline

    ps = await _get_session_or_404(session_id, db)
    if ps.status != "running":
        raise HTTPException(400, f"Cannot pause pipeline in status '{ps.status}'")

    pause_pipeline()
    ps.status = "paused"
    await db.commit()
    await db.refresh(ps)

    msg = ChatMessage(session_id=session_id, role="system", content="Pipeline pausado.")
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    await ws_manager.send_pipeline_chat({"session_id": session_id, "message": _message_to_response(msg)})

    return _session_to_response(ps)


@router.post("/sessions/{session_id}/resume", response_model=SessionResponse)
async def resume_pipeline_endpoint(session_id: str, db: AsyncSession = Depends(get_session)):
    """Resume a paused pipeline."""
    from src.api.pipeline_runner import resume_pipeline

    ps = await _get_session_or_404(session_id, db)
    if ps.status != "paused":
        raise HTTPException(400, f"Cannot resume pipeline in status '{ps.status}'")

    resume_pipeline()
    ps.status = "running"
    await db.commit()
    await db.refresh(ps)

    msg = ChatMessage(session_id=session_id, role="system", content="Pipeline reanudado.")
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    await ws_manager.send_pipeline_chat({"session_id": session_id, "message": _message_to_response(msg)})

    return _session_to_response(ps)


@router.post("/sessions/{session_id}/resume-checkpoint", response_model=SessionResponse)
async def resume_from_checkpoint(session_id: str, db: AsyncSession = Depends(get_session)):
    """Resume the pipeline from the last checkpoint (re-launches the flow)."""
    from src.api.pipeline_runner import run_pipeline

    ps = await _get_session_or_404(session_id, db)
    if ps.status not in ("error", "stopped", "paused"):
        raise HTTPException(400, f"Cannot resume-checkpoint in status '{ps.status}'")

    # Find last GOOD checkpoint (skip "failed" crash checkpoints)
    result = await db.execute(
        select(PipelineCheckpoint)
        .where(PipelineCheckpoint.session_id == session_id)
        .where(PipelineCheckpoint.status.in_(["in_progress", "completed"]))
        .order_by(PipelineCheckpoint.id.desc())
        .limit(1)
    )
    cp = result.scalar_one_or_none()
    if not cp:
        raise HTTPException(404, "No checkpoint found for this session")

    resume_from = (cp.phase_name, cp.crew_index)

    ps.status = "running"
    await db.commit()
    await db.refresh(ps)

    status_label = "completada" if cp.status == "completed" else f"crew #{cp.crew_index} completado"
    msg = ChatMessage(
        session_id=session_id, role="system",
        content=f"Reanudando pipeline desde checkpoint: fase={cp.phase_name} ({status_label}). Crews anteriores se omitiran.",
    )
    db.add(msg)
    await db.commit()
    await db.refresh(msg)
    await ws_manager.send_pipeline_chat({"session_id": session_id, "message": _message_to_response(msg)})

    task = asyncio.create_task(
        run_pipeline(session_id, pipeline_mode=ps.pipeline_mode or "normal", resume_from=resume_from)
    )
    _running_tasks[session_id] = task
    task.add_done_callback(lambda t: _running_tasks.pop(session_id, None))

    return _session_to_response(ps)


@router.post("/sessions/{session_id}/stop", response_model=SessionResponse)
async def stop_pipeline_endpoint(session_id: str, db: AsyncSession = Depends(get_session)):
    """Stop a running or paused pipeline."""
    from src.api.pipeline_runner import stop_pipeline

    ps = await _get_session_or_404(session_id, db)
    if ps.status not in ("running", "paused"):
        raise HTTPException(400, f"Cannot stop pipeline in status '{ps.status}'")

    stop_pipeline()
    # Status will be set to "stopped" by pipeline_runner when it catches PipelineStopped
    return _session_to_response(ps)


# --- Messages ---


@router.get("/sessions/{session_id}/messages", response_model=list[MessageResponse])
async def get_messages(session_id: str, db: AsyncSession = Depends(get_session)):
    """Get chat messages for a session."""
    await _get_session_or_404(session_id, db)
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
    )
    messages = result.scalars().all()
    return [_message_to_response(m) for m in messages]


@router.post("/sessions/{session_id}/messages", response_model=MessageResponse)
async def send_message(
    session_id: str,
    data: MessageCreate,
    db: AsyncSession = Depends(get_session),
):
    """Send a chat message in a session."""
    ps = await _get_session_or_404(session_id, db)

    msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=data.content,
        attachment_filename=data.attachment_filename,
        attachment_content=data.attachment_content,
    )
    db.add(msg)

    # Move to ready if still in setup
    if ps.status == "setup":
        ps.status = "ready"

    await db.commit()
    await db.refresh(msg)

    await ws_manager.send_pipeline_chat({
        "session_id": session_id,
        "message": _message_to_response(msg),
    })

    return _message_to_response(msg)


@router.post("/sessions/{session_id}/upload", response_model=MessageResponse)
async def upload_file(
    session_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_session),
):
    """Upload a .md file as a chat message attachment."""
    ps = await _get_session_or_404(session_id, db)

    if not file.filename or not file.filename.endswith(".md"):
        raise HTTPException(400, "Only .md files are accepted")

    content_bytes = await file.read()
    file_content = content_bytes.decode("utf-8")

    msg = ChatMessage(
        session_id=session_id,
        role="user",
        content=f"Archivo adjunto: {file.filename}",
        attachment_filename=file.filename,
        attachment_content=file_content,
    )
    db.add(msg)

    if ps.status == "setup":
        ps.status = "ready"

    await db.commit()
    await db.refresh(msg)

    await ws_manager.send_pipeline_chat({
        "session_id": session_id,
        "message": _message_to_response(msg),
    })

    return _message_to_response(msg)


# --- Agent Logs ---


class AgentLogResponse(BaseModel):
    id: int
    session_id: str
    agent_id: str
    event_type: str
    prompt_summary: str | None
    input_tokens: int
    output_tokens: int
    total_tokens: int
    duration_ms: int
    model: str | None
    created_at: str

    class Config:
        from_attributes = True


@router.get("/sessions/{session_id}/logs", response_model=list[AgentLogResponse])
async def get_agent_logs(
    session_id: str,
    agent_id: str | None = None,
    db: AsyncSession = Depends(get_session),
):
    """Get agent LLM call logs for a session, optionally filtered by agent_id."""
    await _get_session_or_404(session_id, db)
    query = select(AgentLog).where(AgentLog.session_id == session_id)
    if agent_id:
        query = query.where(AgentLog.agent_id == agent_id)
    query = query.order_by(AgentLog.created_at.asc())
    result = await db.execute(query)
    logs = result.scalars().all()
    return [_log_to_response(l) for l in logs]


# --- Approval Gates ---


@router.post("/sessions/{session_id}/approve")
async def submit_approval(session_id: str, body: ApprovalDecision):
    """Submit a user decision for a pending approval gate."""
    from src.infrastructure.approval.gate_controller import submit_gate_decision

    if body.decision not in ("approved", "rejected", "modified"):
        raise HTTPException(400, f"Invalid decision: {body.decision}")

    found = await submit_gate_decision(body.gate_id, body.decision, body.comment)
    if not found:
        raise HTTPException(404, "Gate not found or already decided")
    return {"status": "ok", "gate_id": body.gate_id, "decision": body.decision}


@router.get("/sessions/{session_id}/gates")
async def list_gates(session_id: str):
    """List all approval gates for a session."""
    from src.infrastructure.approval.gate_controller import get_gates_for_session
    return await get_gates_for_session(session_id)


@router.get("/sessions/{session_id}/gates/pending")
async def get_pending_gate_endpoint(session_id: str):
    """Get the current pending approval gate, if any."""
    from src.infrastructure.approval.gate_controller import get_pending_gate
    gate = await get_pending_gate(session_id)
    if not gate:
        return {"gate": None}
    return {"gate": gate}


# --- Execution Logs (Ronda 3) ---


@router.get("/sessions/{session_id}/execution-logs")
async def get_execution_logs(
    session_id: str,
    event_type: str | None = None,
    agent_id: str | None = None,
    phase: str | None = None,
    limit: int = Query(default=100, le=500),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_session),
):
    """Get execution logs — paginated, filterable."""
    await _get_session_or_404(session_id, db)
    query = select(PipelineExecutionLog).where(PipelineExecutionLog.session_id == session_id)
    if event_type:
        query = query.where(PipelineExecutionLog.event_type == event_type)
    if agent_id:
        query = query.where(PipelineExecutionLog.agent_id == agent_id)
    if phase:
        query = query.where(PipelineExecutionLog.phase_name == phase)
    query = query.order_by(PipelineExecutionLog.created_at.asc()).offset(offset).limit(limit)
    result = await db.execute(query)
    logs = result.scalars().all()
    return [_exec_log_to_response(l) for l in logs]


@router.get("/sessions/{session_id}/execution-logs/{log_id}")
async def get_execution_log_detail(session_id: str, log_id: int, db: AsyncSession = Depends(get_session)):
    """Get a single execution log entry with full content."""
    result = await db.execute(
        select(PipelineExecutionLog)
        .where(PipelineExecutionLog.id == log_id)
        .where(PipelineExecutionLog.session_id == session_id)
    )
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(404, "Execution log not found")
    return _exec_log_to_response(log)


@router.get("/sessions/{session_id}/token-summary")
async def get_token_summary(session_id: str, db: AsyncSession = Depends(get_session)):
    """Get token usage summary — aggregated by agent, model."""
    await _get_session_or_404(session_id, db)

    # By agent
    result = await db.execute(
        select(
            AgentLog.agent_id,
            func.sum(AgentLog.input_tokens).label("input_tokens"),
            func.sum(AgentLog.output_tokens).label("output_tokens"),
            func.sum(AgentLog.total_tokens).label("total_tokens"),
            func.count().label("call_count"),
        )
        .where(AgentLog.session_id == session_id)
        .group_by(AgentLog.agent_id)
        .order_by(func.sum(AgentLog.total_tokens).desc())
    )
    by_agent = [
        {
            "agent_id": row.agent_id,
            "input_tokens": row.input_tokens or 0,
            "output_tokens": row.output_tokens or 0,
            "total_tokens": row.total_tokens or 0,
            "call_count": row.call_count,
        }
        for row in result
    ]

    # By model
    result = await db.execute(
        select(
            AgentLog.model,
            func.sum(AgentLog.input_tokens).label("input_tokens"),
            func.sum(AgentLog.output_tokens).label("output_tokens"),
            func.sum(AgentLog.total_tokens).label("total_tokens"),
            func.count().label("call_count"),
        )
        .where(AgentLog.session_id == session_id)
        .group_by(AgentLog.model)
    )
    by_model = [
        {
            "model": row.model or "unknown",
            "input_tokens": row.input_tokens or 0,
            "output_tokens": row.output_tokens or 0,
            "total_tokens": row.total_tokens or 0,
            "call_count": row.call_count,
        }
        for row in result
    ]

    # Totals
    total_input = sum(a["input_tokens"] for a in by_agent)
    total_output = sum(a["output_tokens"] for a in by_agent)

    return {
        "total_input_tokens": total_input,
        "total_output_tokens": total_output,
        "total_tokens": total_input + total_output,
        "by_agent": by_agent,
        "by_model": by_model,
    }


@router.get("/sessions/{session_id}/execution-logs/export")
async def export_execution_logs(
    session_id: str,
    db: AsyncSession = Depends(get_session),
):
    """Export all execution logs as JSON."""
    await _get_session_or_404(session_id, db)
    result = await db.execute(
        select(PipelineExecutionLog)
        .where(PipelineExecutionLog.session_id == session_id)
        .order_by(PipelineExecutionLog.created_at.asc())
    )
    logs = result.scalars().all()
    return [_exec_log_to_response(l) for l in logs]


# --- Helpers ---


async def _get_session_or_404(session_id: str, db: AsyncSession) -> PipelineSession:
    result = await db.execute(
        select(PipelineSession).where(PipelineSession.session_id == session_id)
    )
    ps = result.scalar_one_or_none()
    if not ps:
        raise HTTPException(404, "Session not found")
    return ps


def _session_to_response(ps: PipelineSession) -> dict:
    return {
        "session_id": ps.session_id,
        "project_name": ps.project_name,
        "root_folder": ps.root_folder,
        "permissions": ps.permissions,
        "status": ps.status,
        "pipeline_mode": getattr(ps, "pipeline_mode", "normal") or "normal",
        "current_phase": getattr(ps, "current_phase", None),
        "created_at": ps.created_at.isoformat() if ps.created_at else None,
        "started_at": ps.started_at.isoformat() if ps.started_at else None,
    }


def _message_to_response(msg: ChatMessage) -> dict:
    return {
        "id": msg.id,
        "session_id": msg.session_id,
        "role": msg.role,
        "agent_id": msg.agent_id,
        "content": msg.content,
        "attachment_filename": msg.attachment_filename,
        "attachment_content": msg.attachment_content,
        "created_at": msg.created_at.isoformat() if msg.created_at else None,
    }


def _log_to_response(log: AgentLog) -> dict:
    return {
        "id": log.id,
        "session_id": log.session_id,
        "agent_id": log.agent_id,
        "event_type": log.event_type,
        "prompt_summary": log.prompt_summary,
        "input_tokens": log.input_tokens,
        "output_tokens": log.output_tokens,
        "total_tokens": log.total_tokens,
        "duration_ms": log.duration_ms,
        "model": log.model,
        "created_at": log.created_at.isoformat() if log.created_at else None,
    }


def _exec_log_to_response(log: PipelineExecutionLog) -> dict:
    return {
        "id": log.id,
        "session_id": log.session_id,
        "event_type": log.event_type,
        "phase_name": log.phase_name,
        "agent_id": log.agent_id,
        "content": log.content,
        "metadata": log.metadata_,
        "created_at": log.created_at.isoformat() if log.created_at else None,
    }
