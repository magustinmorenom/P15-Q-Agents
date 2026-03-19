"""ApprovalGateController — blocks the sync thread until the user responds."""

from __future__ import annotations

import asyncio
import logging
import threading
from datetime import datetime, timezone

from sqlalchemy import select, update

from src.infrastructure.database.connection import get_session_factory
from src.infrastructure.database.models import ApprovalGate
from src.infrastructure.websocket.manager import ws_manager

logger = logging.getLogger(__name__)

# Module-level registry of pending gates: gate_id → threading.Event
_pending_gates: dict[int, threading.Event] = {}
_gate_results: dict[int, tuple[str, str]] = {}  # gate_id → (decision, comment)


class ApprovalGateController:
    """Blocks the sync CrewAI thread until the user responds via the API.

    Flow:
    1. Creates a row in approval_gates (via run_coroutine_threadsafe)
    2. Broadcasts WS event "approval_request"
    3. Blocks on threading.Event.wait(timeout)
    4. Returns (decision, comment)
    """

    def __init__(self, session_id: str, loop: asyncio.AbstractEventLoop):
        self.session_id = session_id
        self.loop = loop

    def _run(self, coro):
        future = asyncio.run_coroutine_threadsafe(coro, self.loop)
        return future.result(timeout=30)

    def request_approval(
        self,
        phase_name: str,
        description: str,
        context: dict | None = None,
        gate_type: str = "phase",
        timeout: float = 3600,
    ) -> tuple[str, str]:
        """Block until user approves/rejects. Returns (decision, comment)."""
        gate_id = self._run(self._create_gate(phase_name, description, context or {}, gate_type))

        # Create a blocking event
        event = threading.Event()
        _pending_gates[gate_id] = event

        # Broadcast approval request via WS
        self._run(ws_manager.broadcast("approval_request", {
            "session_id": self.session_id,
            "gate_id": gate_id,
            "phase_name": phase_name,
            "gate_type": gate_type,
            "description": description,
            "context": context or {},
        }))

        logger.info("Approval gate %d created for phase %s — waiting for user", gate_id, phase_name)

        # Block the sync thread
        event.wait(timeout=timeout)

        # Clean up and get result
        _pending_gates.pop(gate_id, None)
        decision, comment = _gate_results.pop(gate_id, ("approved", ""))

        logger.info("Approval gate %d resolved: %s", gate_id, decision)
        return (decision, comment)

    async def _create_gate(
        self, phase_name: str, description: str, context: dict, gate_type: str,
    ) -> int:
        factory = get_session_factory()
        async with factory() as db:
            gate = ApprovalGate(
                session_id=self.session_id,
                phase_name=phase_name,
                gate_type=gate_type,
                description=description,
                context_json=context,
            )
            db.add(gate)
            await db.commit()
            await db.refresh(gate)
            return gate.id


# ── Called from the async API layer ──────────────────────────────────────────

async def submit_gate_decision(
    gate_id: int, decision: str, comment: str | None = None,
) -> bool:
    """Submit a user decision for a pending approval gate. Returns True if gate was pending."""
    factory = get_session_factory()
    async with factory() as db:
        await db.execute(
            update(ApprovalGate)
            .where(ApprovalGate.id == gate_id)
            .values(
                status=decision,
                user_comment=comment or "",
                decided_at=datetime.now(timezone.utc),
            )
        )
        await db.commit()

    # Unblock the sync thread
    event = _pending_gates.get(gate_id)
    if event:
        _gate_results[gate_id] = (decision, comment or "")
        event.set()
        return True

    logger.warning("Gate %d not found in pending gates (may have timed out)", gate_id)
    return False


async def get_gates_for_session(session_id: str) -> list[dict]:
    """Get all approval gates for a session."""
    factory = get_session_factory()
    async with factory() as db:
        result = await db.execute(
            select(ApprovalGate)
            .where(ApprovalGate.session_id == session_id)
            .order_by(ApprovalGate.created_at.asc())
        )
        gates = result.scalars().all()
        return [_gate_to_dict(g) for g in gates]


async def get_pending_gate(session_id: str) -> dict | None:
    """Get the current pending gate for a session, if any."""
    factory = get_session_factory()
    async with factory() as db:
        result = await db.execute(
            select(ApprovalGate)
            .where(ApprovalGate.session_id == session_id)
            .where(ApprovalGate.status == "pending")
            .order_by(ApprovalGate.created_at.desc())
            .limit(1)
        )
        gate = result.scalar_one_or_none()
        if gate:
            return _gate_to_dict(gate)
        return None


def _gate_to_dict(gate: ApprovalGate) -> dict:
    return {
        "id": gate.id,
        "session_id": gate.session_id,
        "phase_name": gate.phase_name,
        "gate_type": gate.gate_type,
        "status": gate.status,
        "description": gate.description,
        "context_json": gate.context_json,
        "user_comment": gate.user_comment,
        "decided_at": gate.decided_at.isoformat() if gate.decided_at else None,
        "created_at": gate.created_at.isoformat() if gate.created_at else None,
    }
