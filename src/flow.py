"""QAgentsFlow — Main pipeline orchestrating all 27 agents via CrewAI Flow."""

from __future__ import annotations

import os
import time
import traceback
from typing import TYPE_CHECKING, Protocol

from anthropic import APIStatusError, APITimeoutError, RateLimitError

from crewai.flow.flow import Flow, listen, router, start

from src.infrastructure.llm_config import AGENT_LLM_MAP, get_llm_for_agent
from src.state import FlowState

if TYPE_CHECKING:
    from src.infrastructure.approval.gate_controller import ApprovalGateController
    from src.infrastructure.checkpoint.manager import CheckpointManager
    from src.infrastructure.logging.execution_logger import ExecutionLogger


# ── Reporter protocol ────────────────────────────────────────────────────────

class PipelineReporter(Protocol):
    """Callback interface for pipeline progress reporting."""

    def phase(self, name: str, description: str) -> None: ...
    def agent_start(self, agent_id: str, task: str) -> None: ...
    def agent_done(self, agent_id: str, summary: str) -> None: ...
    def agent_error(self, agent_id: str, error: str) -> None: ...
    def llm_event(
        self, agent_id: str, prompt_summary: str,
        input_tokens: int, output_tokens: int, duration_ms: int, model: str,
    ) -> None: ...


class _NullReporter:
    """No-op reporter for standalone usage (testing, CLI)."""

    def phase(self, name: str, description: str) -> None:
        print(f"▶ Phase: {name} — {description}")

    def agent_start(self, agent_id: str, task: str) -> None:
        print(f"  [{agent_id}] Starting: {task}")

    def agent_done(self, agent_id: str, summary: str) -> None:
        print(f"  [{agent_id}] Done: {summary}")

    def agent_error(self, agent_id: str, error: str) -> None:
        print(f"  [{agent_id}] ERROR: {error}")

    def llm_event(
        self, agent_id: str, prompt_summary: str,
        input_tokens: int, output_tokens: int, duration_ms: int, model: str,
    ) -> None:
        print(f"  [{agent_id}] LLM: {input_tokens}+{output_tokens} tokens ({duration_ms}ms)")


# ── Constants ─────────────────────────────────────────────────────────────────

MAX_CREW_RETRIES = 3
# Status codes that are safe to retry (overloaded, rate limit, bad gateway, etc.)
_RETRYABLE_STATUS_CODES = {429, 502, 503, 529}

# Ordered list of phase method names for resume skip logic
PHASE_ORDER = [
    "initialize",
    "setup_governance",
    "design_solution",
    "run_discovery",
    "run_design",
    "run_bootstrap",
    "run_execution",
    "run_control",
    "run_delivery",
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_crew_inputs(state: FlowState) -> dict:
    """Build the inputs dict passed to every crew kickoff."""
    return {
        "project_name": state.project_name,
        "project_description": state.project_description,
        "root_folder": state.root_folder,
        # Template variables used by specific crews
        "modulo": "general",  # agent_008, agent_009 tasks.yaml
        "module_name": "core",  # agent_015 tasks.yaml
        "user_requirements": state.project_description,  # Ronda 5: analyst reads full brief
    }


def _run_crew(
    crew_class: type,
    agent_id: str,
    task_desc: str,
    done_msg: str,
    reporter: PipelineReporter,
    inputs: dict,
    mode: str = "normal",
) -> str | None:
    """Instantiate a crew, run kickoff, report progress. Returns raw result string.

    Retries up to MAX_CREW_RETRIES times on transient API errors (529, timeout,
    rate limit) with exponential backoff.
    """
    # Check pause/stop before starting each crew
    from src.api.pipeline_runner import check_pipeline_control
    check_pipeline_control()  # blocks if paused, raises PipelineStopped if stopped

    # Set project root env for FileWriterTool isolation
    root_folder = inputs.get("root_folder", "")
    if root_folder:
        os.environ["Q_AGENTS_PROJECT_ROOT"] = root_folder

    reporter.agent_start(agent_id, task_desc)
    for attempt in range(1, MAX_CREW_RETRIES + 1):
        try:
            t0 = time.monotonic()
            crew_instance = crew_class()

            # Override LLM based on pipeline mode (dry_run / mock)
            if mode != "normal":
                llm = get_llm_for_agent(agent_id, mode=mode)
                crew_instance._llm_override = llm

            crew_obj = crew_instance.crew()

            # If mode override, apply LLM to all agents in the crew
            if mode != "normal" and hasattr(crew_instance, "_llm_override"):
                for ag in crew_obj.agents:
                    ag.llm = crew_instance._llm_override

            # Register role→agent_id mapping for the detail listener
            from src.infrastructure.events.agent_detail_listener import register_agent_mapping
            for ag in crew_obj.agents:
                register_agent_mapping(agent_id, ag.role)
            result = crew_obj.kickoff(inputs=inputs)
            elapsed = int((time.monotonic() - t0) * 1000)
            result_str = str(result) if result else ""

            # Report token usage from CrewOutput
            if hasattr(result, "token_usage") and result.token_usage:
                usage = result.token_usage
                llm_type = AGENT_LLM_MAP.get(agent_id, "opus")
                model = f"anthropic/claude-{'sonnet' if llm_type == 'sonnet' else 'opus'}-4-6"
                if mode == "dry_run":
                    model = "dry_run/cheap"
                elif mode == "mock":
                    model = "mock/template"
                reporter.llm_event(
                    agent_id=agent_id,
                    prompt_summary=task_desc,
                    input_tokens=getattr(usage, "prompt_tokens", 0) or 0,
                    output_tokens=getattr(usage, "completion_tokens", 0) or 0,
                    duration_ms=elapsed,
                    model=model,
                )

            reporter.agent_done(agent_id, done_msg)
            return result_str
        except (APIStatusError, RateLimitError, APITimeoutError) as exc:
            is_retryable = isinstance(exc, (RateLimitError, APITimeoutError)) or (
                isinstance(exc, APIStatusError)
                and getattr(exc, "status_code", 0) in _RETRYABLE_STATUS_CODES
            )
            if not is_retryable:
                reporter.agent_error(agent_id, f"{exc}\n{traceback.format_exc()}")
                return None
            if attempt < MAX_CREW_RETRIES:
                wait = 2 ** attempt * 5  # 10s, 20s, 40s
                reporter.agent_error(
                    agent_id,
                    f"Retry {attempt}/{MAX_CREW_RETRIES}: {exc} — waiting {wait}s",
                )
                time.sleep(wait)
                continue
            reporter.agent_error(
                agent_id,
                f"Failed after {MAX_CREW_RETRIES} attempts: {exc}\n{traceback.format_exc()}",
            )
            return None
        except Exception as exc:
            reporter.agent_error(agent_id, f"{exc}\n{traceback.format_exc()}")
            return None
    return None  # unreachable, but satisfies type checker


# ── Flow ──────────────────────────────────────────────────────────────────────
#
# IMPORTANT: CrewAI @listen() triggers on METHOD NAMES, not return values.
# So @listen("initialize") means "run after the method named 'initialize' completes".
#

class QAgentsFlow(Flow[FlowState]):
    """Event-driven pipeline that coordinates all 27 agents."""

    # Set by pipeline_runner before kickoff; default to null reporter.
    reporter: PipelineReporter = _NullReporter()

    # Injected by pipeline_runner
    checkpoint_manager: CheckpointManager | None = None
    execution_logger: ExecutionLogger | None = None
    gate_controller: ApprovalGateController | None = None

    # Resume support: (phase_name, crew_index) to skip to
    resume_from: tuple[str, int] | None = None

    # ── Skip logic for resume ──

    def _should_skip_phase(self, phase_name: str) -> bool:
        """Return True if this phase should be skipped during resume."""
        if not self.resume_from:
            return False
        target_phase, _ = self.resume_from
        if target_phase == phase_name:
            return False  # This is the target — don't skip
        # Skip if target phase comes after this one
        try:
            target_idx = PHASE_ORDER.index(target_phase)
            current_idx = PHASE_ORDER.index(phase_name)
            return current_idx < target_idx
        except ValueError:
            return False

    def _should_skip_crew(self, phase_name: str, crew_index: int) -> bool:
        """Return True if this specific crew in the phase should be skipped."""
        if not self.resume_from:
            return False
        target_phase, target_crew = self.resume_from
        if target_phase != phase_name:
            return False
        # Skip crews before the target crew index
        return crew_index <= target_crew

    def _save_checkpoint(self, phase_name: str, crew_index: int):
        """Save checkpoint after each crew. Safe no-op if no manager."""
        if self.checkpoint_manager:
            self.checkpoint_manager.save_checkpoint(
                phase_name, crew_index, self.state.model_dump(),
            )

    def _save_phase_complete(self, phase_name: str):
        if self.checkpoint_manager:
            self.checkpoint_manager.save_phase_complete(phase_name, self.state.model_dump())

    def _log(self, event_type: str, phase_name: str | None = None, **kwargs):
        if self.execution_logger:
            self.execution_logger.log(event_type, phase_name=phase_name, **kwargs)

    def _request_approval(self, phase_name: str, description: str, context: dict | None = None) -> tuple[str, str]:
        """Request approval before a phase. Returns (decision, comment).

        decision: 'approved' | 'rejected' | 'modified'
        If no gate_controller or mode is mock, auto-approve.
        """
        if not self.gate_controller or self.state.pipeline_mode == "mock":
            return ("approved", "")
        return self.gate_controller.request_approval(phase_name, description, context or {})

    # === PHASE 0: INITIALIZATION ===

    @start()
    def initialize(self):
        self._log("pipeline_start", content=f"Pipeline started: {self.state.project_name}")

        if self._should_skip_phase("initialize"):
            return

        self.reporter.phase("Inicialización", "Activando daemons (Mission Control, Orchestrator, Context Manager)")
        self.state.current_phase = "initializing"
        self.state.active_agents = ["agent_001", "agent_002", "agent_027"]
        self._log("phase_start", "initialize")

        for aid, task_desc, done_msg in [
            ("agent_001", "Monitoreo del pipeline", "Mission Control activado."),
            ("agent_002", "Coordinación de agentes", "Orchestrator listo."),
            ("agent_027", "Gestión de contexto", "Context Manager inicializado."),
        ]:
            self.reporter.agent_start(aid, task_desc)
            self.reporter.agent_done(aid, done_msg)

        self.state.current_phase = "ready"
        self._save_phase_complete("initialize")
        self._log("phase_complete", "initialize")

    # === PHASE 1: GOVERNANCE SETUP ===

    @listen("initialize")
    def setup_governance(self):
        if self._should_skip_phase("setup_governance"):
            return

        decision, comment = self._request_approval(
            "setup_governance",
            "Fase Gobierno: CTO define stack, PO prioriza backlog, PM planifica sprint.",
            {"agents": ["agent_005", "agent_003", "agent_004"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "setup_governance", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Gobierno]: {comment}"

        self.reporter.phase("Gobierno", "CTO define stack, PO prioriza backlog, PM planifica sprint")
        self.state.current_phase = "governance"
        self._log("phase_start", "setup_governance")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("setup_governance", 0):
            from src.crews.layer_02_gobierno.agent_005_cto_architect.crew import CTOArchitectCrew
            _run_crew(CTOArchitectCrew, "agent_005", "Definiendo stack tecnológico y estándares",
                      "Stack y estándares definidos.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("setup_governance", 0)

        if not self._should_skip_crew("setup_governance", 1):
            from src.crews.layer_02_gobierno.agent_003_product_owner.crew import ProductOwnerCrew
            _run_crew(ProductOwnerCrew, "agent_003", "Priorizando backlog con WSJF",
                      "Backlog priorizado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("setup_governance", 1)

        if not self._should_skip_crew("setup_governance", 2):
            from src.crews.layer_02_gobierno.agent_004_project_manager.crew import ProjectManagerCrew
            _run_crew(ProjectManagerCrew, "agent_004", "Planificando Sprint 1",
                      "Sprint 1 planificado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("setup_governance", 2)

        self.state.current_sprint = 1
        self._save_phase_complete("setup_governance")
        self._log("phase_complete", "setup_governance")

    # === PHASE 2: SOLUTION ARCHITECTURE ===

    @listen("setup_governance")
    def design_solution(self):
        if self._should_skip_phase("design_solution"):
            return

        decision, comment = self._request_approval(
            "design_solution",
            "Fase Solución: Evaluación tecnológica y arquitectura.",
            {"agents": ["agent_007", "agent_006"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "design_solution", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Solución]: {comment}"

        self.reporter.phase("Solución", "Evaluación tecnológica y arquitectura de solución")
        self.state.current_phase = "solution"
        self._log("phase_start", "design_solution")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("design_solution", 0):
            from src.crews.layer_03_solucion.agent_007_technology_evaluation.crew import TechnologyEvaluationCrew
            _run_crew(TechnologyEvaluationCrew, "agent_007", "Evaluando tecnologías",
                      "Evaluación tecnológica completada.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("design_solution", 0)

        if not self._should_skip_crew("design_solution", 1):
            from src.crews.layer_03_solucion.agent_006_solution_architect.crew import SolutionArchitectCrew
            _run_crew(SolutionArchitectCrew, "agent_006", "Diseñando arquitectura (SAD, contratos, bounded contexts)",
                      "Arquitectura definida.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("design_solution", 1)

        self._save_phase_complete("design_solution")
        self._log("phase_complete", "design_solution")

    # === PHASE 3: DISCOVERY ===

    @listen("design_solution")
    def run_discovery(self):
        if self._should_skip_phase("run_discovery"):
            return

        decision, comment = self._request_approval(
            "run_discovery",
            "Fase Discovery: Análisis funcional, detección de gaps, backlog.",
            {"agents": ["agent_008", "agent_009", "agent_011"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_discovery", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Discovery]: {comment}"

        self.reporter.phase("Discovery", "Análisis funcional, gaps, backlog")
        self.state.current_phase = "discovery"
        self._log("phase_start", "run_discovery")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_discovery", 0):
            from src.crews.layer_04_discovery.agent_008_functional_analyst.crew import FunctionalAnalystCrew
            _run_crew(FunctionalAnalystCrew, "agent_008", "Elicitando historias de usuario",
                      "Análisis funcional completado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_discovery", 0)

        if not self._should_skip_crew("run_discovery", 1):
            from src.crews.layer_04_discovery.agent_009_gap_detection.crew import GapDetectionCrew
            gap_result = _run_crew(GapDetectionCrew, "agent_009", "Detectando gaps en requerimientos",
                                   "Detección de gaps finalizada.", self.reporter, inputs, self.state.pipeline_mode)
            self.state.has_gaps = bool(gap_result and ("CRITICAL" in gap_result or "HIGH" in gap_result))
            self._save_checkpoint("run_discovery", 1)

        if not self._should_skip_crew("run_discovery", 2):
            from src.crews.layer_04_discovery.agent_011_backlog_manager.crew import BacklogManagerCrew
            _run_crew(BacklogManagerCrew, "agent_011", "Normalizando backlog",
                      "Backlog normalizado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_discovery", 2)

        self._save_phase_complete("run_discovery")
        self._log("phase_complete", "run_discovery")

    # === PHASE 4: DESIGN ===

    @listen("run_discovery")
    def run_design(self):
        if self._should_skip_phase("run_design"):
            return

        if self.state.has_gaps:
            inputs = _get_crew_inputs(self.state)
            from src.crews.layer_04_discovery.agent_010_client_interface.crew import ClientInterfaceCrew
            _run_crew(ClientInterfaceCrew, "agent_010", "Resolviendo gaps con cliente",
                      "Gaps resueltos.", self.reporter, inputs, self.state.pipeline_mode)
            self.state.has_gaps = False

        decision, comment = self._request_approval(
            "run_design",
            "Fase Diseño: UX flows, UI specs, validación de consistencia.",
            {"agents": ["agent_012", "agent_013", "agent_014"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_design", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Diseño]: {comment}"

        self.reporter.phase("Diseño", "UX flows, UI specs, validación de consistencia")
        self.state.current_phase = "design"
        self._log("phase_start", "run_design")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_design", 0):
            from src.crews.layer_05_diseno.agent_012_ux_agent.crew import UXAgentCrew
            _run_crew(UXAgentCrew, "agent_012", "Diseñando flujos UX y wireframes",
                      "Flujos UX definidos.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_design", 0)

        if not self._should_skip_crew("run_design", 1):
            from src.crews.layer_05_diseno.agent_013_ui_agent.crew import UIAgentCrew
            _run_crew(UIAgentCrew, "agent_013", "Creando especificaciones UI de alta fidelidad",
                      "Specs UI completadas.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_design", 1)

        if not self._should_skip_crew("run_design", 2):
            from src.crews.layer_05_diseno.agent_014_ui_consistency_guardian.crew import UIConsistencyGuardianCrew
            _run_crew(UIConsistencyGuardianCrew, "agent_014", "Validando consistencia UI",
                      "Consistencia UI aprobada.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_design", 2)

        self._save_phase_complete("run_design")
        self._log("phase_complete", "run_design")

    # === PHASE 5: BOOTSTRAP ===

    @listen("run_design")
    def run_bootstrap(self):
        if self._should_skip_phase("run_bootstrap"):
            return

        decision, comment = self._request_approval(
            "run_bootstrap",
            "Fase Bootstrap: Scaffolding del proyecto y esquema de base de datos.",
            {"agents": ["agent_015", "agent_019"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_bootstrap", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Bootstrap]: {comment}"

        self.reporter.phase("Bootstrap", "Scaffolding del proyecto y esquema de base de datos")
        self.state.current_phase = "bootstrap"
        self._log("phase_start", "run_bootstrap")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_bootstrap", 0):
            from src.crews.layer_06_bootstrap.agent_015_scaffolding.crew import ScaffoldingCrew
            _run_crew(ScaffoldingCrew, "agent_015", "Generando estructura del proyecto",
                      "Proyecto scaffoldeado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_bootstrap", 0)

        if not self._should_skip_crew("run_bootstrap", 1):
            from src.crews.layer_08_datos.agent_019_dba.crew import DBACrew
            _run_crew(DBACrew, "agent_019", "Diseñando esquema de base de datos",
                      "Esquema DB diseñado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_bootstrap", 1)

        self._save_phase_complete("run_bootstrap")
        self._log("phase_complete", "run_bootstrap")

    # === PHASE 6: EXECUTION ===

    @listen("run_bootstrap")
    def run_execution(self):
        if self._should_skip_phase("run_execution"):
            return

        decision, comment = self._request_approval(
            "run_execution",
            "Fase Ejecución: Generación de código, tests, code review.",
            {"agents": ["agent_016", "agent_017", "agent_018"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_execution", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Ejecución]: {comment}"

        self.reporter.phase("Ejecución", "Generación de código, tests, code review")
        self.state.current_phase = "execution"
        self._log("phase_start", "run_execution")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_execution", 0):
            from src.crews.layer_07_ejecucion.agent_016_code_generator.crew import CodeGeneratorCrew
            _run_crew(CodeGeneratorCrew, "agent_016", "Generando código (backend + frontend)",
                      "Código generado.", self.reporter, inputs, self.state.pipeline_mode)
            self.state.prs_open += 1
            self._save_checkpoint("run_execution", 0)

        if not self._should_skip_crew("run_execution", 1):
            from src.crews.layer_07_ejecucion.agent_017_test_automation.crew import TestAutomationCrew
            _run_crew(TestAutomationCrew, "agent_017", "Creando y ejecutando tests",
                      "Tests completados.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_execution", 1)

        if not self._should_skip_crew("run_execution", 2):
            from src.crews.layer_07_ejecucion.agent_018_code_reviewer.crew import CodeReviewerCrew
            _run_crew(CodeReviewerCrew, "agent_018", "Revisando código (code review)",
                      "Code review completado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_execution", 2)

        self.state.stories_completed += 1
        self._save_phase_complete("run_execution")
        self._log("phase_complete", "run_execution")

    # === PHASE 7: CONTROL ===

    @listen("run_execution")
    def run_control(self):
        if self._should_skip_phase("run_control"):
            return

        decision, comment = self._request_approval(
            "run_control",
            "Fase Control: Governance, drift audit, seguridad.",
            {"agents": ["agent_021", "agent_022", "agent_023"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_control", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Control]: {comment}"

        self.reporter.phase("Control", "Governance, drift audit, seguridad")
        self.state.current_phase = "control"
        self._log("phase_start", "run_control")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_control", 0):
            from src.crews.layer_09_control.agent_021_architecture_governance.crew import ArchitectureGovernanceCrew
            _run_crew(ArchitectureGovernanceCrew, "agent_021", "Validando gobernanza arquitectónica",
                      "Governance OK.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_control", 0)

        if not self._should_skip_crew("run_control", 1):
            from src.crews.layer_09_control.agent_022_drift_audit.crew import DriftAuditCrew
            _run_crew(DriftAuditCrew, "agent_022", "Auditando drift (plan vs realidad)",
                      "Drift audit completado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_control", 1)

        if not self._should_skip_crew("run_control", 2):
            from src.crews.layer_09_control.agent_023_security.crew import SecurityCrew
            _run_crew(SecurityCrew, "agent_023", "Escaneando vulnerabilidades de seguridad",
                      "Seguridad analizada.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_control", 2)

        self._save_phase_complete("run_control")
        self._log("phase_complete", "run_control")

    # === PHASE 8: DELIVERY ===

    @listen("run_control")
    def run_delivery(self):
        if self._should_skip_phase("run_delivery"):
            return

        decision, comment = self._request_approval(
            "run_delivery",
            "Fase Entrega: CI/CD deploy y validación de release.",
            {"agents": ["agent_025", "agent_026"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_delivery", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Entrega]: {comment}"

        self.reporter.phase("Entrega", "CI/CD deploy y validación de release")
        self.state.current_phase = "delivery"
        self._log("phase_start", "run_delivery")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_delivery", 0):
            from src.crews.layer_10_entrega.agent_025_cicd.crew import CICDCrew
            _run_crew(CICDCrew, "agent_025", "Desplegando a staging",
                      "Deploy completado.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_delivery", 0)

        release_result = None
        if not self._should_skip_crew("run_delivery", 1):
            from src.crews.layer_10_entrega.agent_026_release_validation.crew import ReleaseValidationCrew
            release_result = _run_crew(ReleaseValidationCrew, "agent_026", "Validando release (GO/NO-GO)",
                                       "Release validada.", self.reporter, inputs, self.state.pipeline_mode)
            self._save_checkpoint("run_delivery", 1)

        self.state.release_ready = bool(release_result and "GO" in release_result)
        self.state.completed_phases.append(f"sprint_{self.state.current_sprint}")
        self._save_phase_complete("run_delivery")
        self._log("pipeline_complete", content="Pipeline completed successfully")
