"""Pydantic FlowState for Q-Agents pipeline."""

from pydantic import BaseModel, Field


class FlowState(BaseModel):
    """Shared state for the Q-Agents Flow pipeline."""

    # Project context
    project_name: str = ""
    project_description: str = ""

    # Output isolation & mode
    root_folder: str = ""
    pipeline_mode: str = "normal"  # normal | dry_run | mock

    # Pipeline control
    current_phase: str = "idle"  # idle, discovery, design, bootstrap, execution, control, delivery
    active_agents: list[str] = Field(default_factory=list)
    completed_phases: list[str] = Field(default_factory=list)

    # Artifacts tracking
    backlog_items: int = 0
    stories_completed: int = 0
    prs_open: int = 0
    prs_merged: int = 0

    # Sprint info
    current_sprint: int = 0
    sprint_velocity: float = 0.0

    # Quality metrics
    test_coverage: float = 0.0
    security_score: str = "N/A"
    architecture_compliance: float = 0.0

    # Flags
    has_gaps: bool = False
    has_blockers: bool = False
    release_ready: bool = False

    # Error tracking
    errors: list[dict] = Field(default_factory=list)
