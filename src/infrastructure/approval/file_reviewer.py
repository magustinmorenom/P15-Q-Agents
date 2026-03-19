"""FileReviewer — batch file review at the end of each phase.

Instead of blocking on every file write, files are queued and reviewed
as a batch at the end of each phase. Uses the ApprovalGateController
to show the files to the user for approval.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.infrastructure.approval.gate_controller import ApprovalGateController

logger = logging.getLogger(__name__)


class FileReviewer:
    """Accumulates files for batch review before writing to disk."""

    def __init__(self, gate_controller: ApprovalGateController | None = None):
        self.gate_controller = gate_controller
        self.pending_files: dict[str, str] = {}  # path → content
        self.active = gate_controller is not None

    def queue_file(self, path: str, content: str) -> None:
        """Queue a file for review instead of writing it immediately."""
        self.pending_files[path] = content
        logger.debug("File queued for review: %s (%d chars)", path, len(content))

    def request_batch_review(self, phase_name: str) -> dict[str, str]:
        """Send all pending files for user review. Returns approved files.

        If no gate_controller or no pending files, returns all files as-is.
        """
        if not self.pending_files:
            return {}

        if not self.gate_controller:
            # No HITL — auto-approve all
            approved = dict(self.pending_files)
            self.pending_files.clear()
            return approved

        # Build context with file previews (truncated for WS transport)
        file_list = []
        for path, content in self.pending_files.items():
            preview = content[:500] + ("…" if len(content) > 500 else "")
            file_list.append({
                "path": path,
                "size": len(content),
                "preview": preview,
            })

        decision, comment = self.gate_controller.request_approval(
            phase_name=phase_name,
            description=f"Revisión de {len(self.pending_files)} archivo(s) generados en la fase.",
            context={"files": file_list},
            gate_type="file_review",
            timeout=3600,
        )

        if decision == "rejected":
            logger.info("User rejected all %d files for phase %s", len(self.pending_files), phase_name)
            self.pending_files.clear()
            return {}

        # approved or modified — write all files
        approved = dict(self.pending_files)
        self.pending_files.clear()
        return approved

    def write_approved_files(self, approved: dict[str, str]) -> list[str]:
        """Write approved files to disk. Returns list of written paths."""
        written = []
        for path_str, content in approved.items():
            path = Path(path_str)
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                written.append(path_str)
            except Exception as e:
                logger.error("Failed to write file %s: %s", path_str, e)
        return written

    def flush(self, phase_name: str) -> list[str]:
        """Review and write all pending files. Returns written paths."""
        approved = self.request_batch_review(phase_name)
        if not approved:
            return []
        return self.write_approved_files(approved)

    def clear(self) -> None:
        """Discard all pending files."""
        self.pending_files.clear()
