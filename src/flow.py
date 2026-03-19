"""QAgentsFlow — Main pipeline orchestrating all 27 agents (Anthropic SDK direct).

Linear sequential flow: initialize → governance → solution → discovery →
design → bootstrap → execution → control → delivery.

No CrewAI dependency. Uses AgentRunner + AgentCallbacks for direct Anthropic calls.
"""

from __future__ import annotations

import os
import time
import traceback
import logging
from typing import TYPE_CHECKING, Protocol

from anthropic import APIStatusError, APITimeoutError, RateLimitError

from src.infrastructure.llm_config import AGENT_LLM_MAP, get_client, get_model_config
from src.state import FlowState

if TYPE_CHECKING:
    from src.infrastructure.agents.callbacks import AgentCallbacks
    from src.infrastructure.approval.gate_controller import ApprovalGateController
    from src.infrastructure.checkpoint.manager import CheckpointManager
    from src.infrastructure.logging.execution_logger import ExecutionLogger

logger = logging.getLogger(__name__)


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
        print(f"\u25b6 Phase: {name} \u2014 {description}")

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

MAX_AGENT_RETRIES = 3
_RETRYABLE_STATUS_CODES = {429, 502, 503, 529}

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
    """Build the inputs dict passed to every agent module."""
    return {
        "project_name": state.project_name,
        "project_description": state.project_description,
        "root_folder": state.root_folder,
        "modulo": "general",
        "module_name": "core",
        "user_requirements": state.project_description,
    }


def _run_agent(
    agent_module,
    agent_id: str,
    task_desc: str,
    done_msg: str,
    reporter: PipelineReporter,
    inputs: dict,
    mode: str = "normal",
    callbacks_factory=None,
) -> str | None:
    """Execute an agent module with retries and error reporting.

    Replaces the old _run_crew(). Retries on transient API errors with
    exponential backoff (10s, 20s, 40s).
    """
    from src.api.pipeline_runner import check_pipeline_control
    check_pipeline_control()

    root_folder = inputs.get("root_folder", "")
    if root_folder:
        os.environ["Q_AGENTS_PROJECT_ROOT"] = root_folder

    client = get_client(mode)
    model_config = get_model_config(agent_id, mode)
    callbacks = callbacks_factory(agent_id) if callbacks_factory else None

    reporter.agent_start(agent_id, task_desc)
    for attempt in range(1, MAX_AGENT_RETRIES + 1):
        try:
            t0 = time.monotonic()
            result = agent_module.run(client, model_config, inputs, callbacks)
            elapsed = int((time.monotonic() - t0) * 1000)
            result_str = str(result) if result else ""

            # Report token usage from callbacks
            input_tokens = callbacks.total_input_tokens if callbacks else 0
            output_tokens = callbacks.total_output_tokens if callbacks else 0
            llm_type = AGENT_LLM_MAP.get(agent_id, "opus")
            model = f"claude-{'sonnet' if llm_type == 'sonnet' else 'opus'}-4-6"
            if mode == "dry_run":
                model = "claude-haiku-4-5-20251001"
            elif mode == "mock":
                model = "mock/template"
            elif mode == "gemini":
                model = "gemini-2.5-flash-lite"
            reporter.llm_event(
                agent_id=agent_id,
                prompt_summary=task_desc,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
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
            if attempt < MAX_AGENT_RETRIES:
                wait = 2 ** attempt * 5
                reporter.agent_error(
                    agent_id,
                    f"Retry {attempt}/{MAX_AGENT_RETRIES}: {exc} \u2014 waiting {wait}s",
                )
                time.sleep(wait)
                continue
            reporter.agent_error(
                agent_id,
                f"Failed after {MAX_AGENT_RETRIES} attempts: {exc}\n{traceback.format_exc()}",
            )
            return None
        except Exception as exc:
            reporter.agent_error(agent_id, f"{exc}\n{traceback.format_exc()}")
            return None
    return None


# ── Flow ──────────────────────────────────────────────────────────────────────


class QAgentsFlow:
    """Linear pipeline that coordinates all 27 agents."""

    def __init__(self):
        self.state = FlowState()
        self.reporter: PipelineReporter = _NullReporter()
        self.checkpoint_manager: CheckpointManager | None = None
        self.execution_logger: ExecutionLogger | None = None
        self.gate_controller: ApprovalGateController | None = None
        self.resume_from: tuple[str, int] | None = None
        self._callbacks_factory = None

    def set_callbacks_factory(self, factory) -> None:
        """Set a factory: (agent_id) -> AgentCallbacks."""
        self._callbacks_factory = factory

    def kickoff(self):
        """Execute the full pipeline, sequentially."""
        self.initialize()
        self.setup_governance()
        self.design_solution()
        self.run_discovery()
        self.run_design()
        self.run_bootstrap()
        self.run_execution()
        self.run_control()
        self.run_delivery()
        return self.state

    # ── Skip logic for resume ──

    def _should_skip_phase(self, phase_name: str) -> bool:
        if not self.resume_from:
            return False
        target_phase, _ = self.resume_from
        if target_phase == phase_name:
            return False
        try:
            target_idx = PHASE_ORDER.index(target_phase)
            current_idx = PHASE_ORDER.index(phase_name)
            return current_idx < target_idx
        except ValueError:
            return False

    def _should_skip_crew(self, phase_name: str, crew_index: int) -> bool:
        if not self.resume_from:
            return False
        target_phase, target_crew = self.resume_from
        if target_phase != phase_name:
            return False
        return crew_index <= target_crew

    def _save_checkpoint(self, phase_name: str, crew_index: int):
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
        if not self.gate_controller or self.state.pipeline_mode == "mock":
            return ("approved", "")
        return self.gate_controller.request_approval(phase_name, description, context or {})

    def _run(self, agent_module, agent_id: str, task_desc: str, done_msg: str, inputs: dict) -> str | None:
        """Convenience wrapper for _run_agent with flow's reporter and mode."""
        return _run_agent(
            agent_module, agent_id, task_desc, done_msg,
            self.reporter, inputs, self.state.pipeline_mode,
            self._callbacks_factory,
        )

    # === PHASE 0: INITIALIZATION ===

    def initialize(self):
        self._log("pipeline_start", content=f"Pipeline started: {self.state.project_name}")

        if self._should_skip_phase("initialize"):
            return

        self.reporter.phase("Inicializaci\u00f3n", "Activando daemons (Mission Control, Orchestrator, Context Manager)")
        self.state.current_phase = "initializing"
        self.state.active_agents = ["agent_001", "agent_002", "agent_027"]
        self._log("phase_start", "initialize")

        for aid, task_desc, done_msg in [
            ("agent_001", "Monitoreo del pipeline", "Mission Control activado."),
            ("agent_002", "Coordinaci\u00f3n de agentes", "Orchestrator listo."),
            ("agent_027", "Gesti\u00f3n de contexto", "Context Manager inicializado."),
        ]:
            self.reporter.agent_start(aid, task_desc)
            self.reporter.agent_done(aid, done_msg)

        self.state.current_phase = "ready"
        self._save_phase_complete("initialize")
        self._log("phase_complete", "initialize")

    # === PHASE 1: GOVERNANCE SETUP ===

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
            from src.crews.layer_02_gobierno.agent_005_cto_architect import crew as cto
            self._run(cto, "agent_005", "Definiendo stack tecnol\u00f3gico y est\u00e1ndares",
                      "Stack y est\u00e1ndares definidos.", inputs)
            self._save_checkpoint("setup_governance", 0)

        if not self._should_skip_crew("setup_governance", 1):
            from src.crews.layer_02_gobierno.agent_003_product_owner import crew as po
            self._run(po, "agent_003", "Priorizando backlog con WSJF",
                      "Backlog priorizado.", inputs)
            self._save_checkpoint("setup_governance", 1)

        if not self._should_skip_crew("setup_governance", 2):
            from src.crews.layer_02_gobierno.agent_004_project_manager import crew as pm
            self._run(pm, "agent_004", "Planificando Sprint 1",
                      "Sprint 1 planificado.", inputs)
            self._save_checkpoint("setup_governance", 2)

        self.state.current_sprint = 1
        self._save_phase_complete("setup_governance")
        self._log("phase_complete", "setup_governance")

    # === PHASE 2: SOLUTION ARCHITECTURE ===

    def design_solution(self):
        if self._should_skip_phase("design_solution"):
            return

        decision, comment = self._request_approval(
            "design_solution",
            "Fase Soluci\u00f3n: Evaluaci\u00f3n tecnol\u00f3gica y arquitectura.",
            {"agents": ["agent_007", "agent_006"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "design_solution", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Soluci\u00f3n]: {comment}"

        self.reporter.phase("Soluci\u00f3n", "Evaluaci\u00f3n tecnol\u00f3gica y arquitectura de soluci\u00f3n")
        self.state.current_phase = "solution"
        self._log("phase_start", "design_solution")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("design_solution", 0):
            from src.crews.layer_03_solucion.agent_007_technology_evaluation import crew as tech_eval
            self._run(tech_eval, "agent_007", "Evaluando tecnolog\u00edas",
                      "Evaluaci\u00f3n tecnol\u00f3gica completada.", inputs)
            self._save_checkpoint("design_solution", 0)

        if not self._should_skip_crew("design_solution", 1):
            from src.crews.layer_03_solucion.agent_006_solution_architect import crew as sol_arch
            self._run(sol_arch, "agent_006", "Dise\u00f1ando arquitectura (SAD, contratos, bounded contexts)",
                      "Arquitectura definida.", inputs)
            self._save_checkpoint("design_solution", 1)

        self._save_phase_complete("design_solution")
        self._log("phase_complete", "design_solution")

    # === PHASE 3: DISCOVERY ===

    def run_discovery(self):
        if self._should_skip_phase("run_discovery"):
            return

        decision, comment = self._request_approval(
            "run_discovery",
            "Fase Discovery: An\u00e1lisis funcional, detecci\u00f3n de gaps, backlog.",
            {"agents": ["agent_008", "agent_009", "agent_011"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_discovery", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Discovery]: {comment}"

        self.reporter.phase("Discovery", "An\u00e1lisis funcional, gaps, backlog")
        self.state.current_phase = "discovery"
        self._log("phase_start", "run_discovery")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_discovery", 0):
            from src.crews.layer_04_discovery.agent_008_functional_analyst import crew as analyst
            self._run(analyst, "agent_008", "Elicitando historias de usuario",
                      "An\u00e1lisis funcional completado.", inputs)
            self._save_checkpoint("run_discovery", 0)

        if not self._should_skip_crew("run_discovery", 1):
            from src.crews.layer_04_discovery.agent_009_gap_detection import crew as gap_det
            gap_result = self._run(gap_det, "agent_009", "Detectando gaps en requerimientos",
                                   "Detecci\u00f3n de gaps finalizada.", inputs)
            self.state.has_gaps = bool(gap_result and ("CRITICAL" in gap_result or "HIGH" in gap_result))
            self._save_checkpoint("run_discovery", 1)

        if not self._should_skip_crew("run_discovery", 2):
            from src.crews.layer_04_discovery.agent_011_backlog_manager import crew as backlog
            self._run(backlog, "agent_011", "Normalizando backlog",
                      "Backlog normalizado.", inputs)
            self._save_checkpoint("run_discovery", 2)

        self._save_phase_complete("run_discovery")
        self._log("phase_complete", "run_discovery")

    # === PHASE 4: DESIGN ===

    def run_design(self):
        if self._should_skip_phase("run_design"):
            return

        if self.state.has_gaps:
            inputs = _get_crew_inputs(self.state)
            from src.crews.layer_04_discovery.agent_010_client_interface import crew as client_iface
            self._run(client_iface, "agent_010", "Resolviendo gaps con cliente",
                      "Gaps resueltos.", inputs)
            self.state.has_gaps = False

        decision, comment = self._request_approval(
            "run_design",
            "Fase Dise\u00f1o: UX flows, UI specs, validaci\u00f3n de consistencia.",
            {"agents": ["agent_012", "agent_013", "agent_014"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_design", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Dise\u00f1o]: {comment}"

        self.reporter.phase("Dise\u00f1o", "UX flows, UI specs, validaci\u00f3n de consistencia")
        self.state.current_phase = "design"
        self._log("phase_start", "run_design")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_design", 0):
            from src.crews.layer_05_diseno.agent_012_ux_agent import crew as ux
            self._run(ux, "agent_012", "Dise\u00f1ando flujos UX y wireframes",
                      "Flujos UX definidos.", inputs)
            self._save_checkpoint("run_design", 0)

        if not self._should_skip_crew("run_design", 1):
            from src.crews.layer_05_diseno.agent_013_ui_agent import crew as ui
            self._run(ui, "agent_013", "Creando especificaciones UI de alta fidelidad",
                      "Specs UI completadas.", inputs)
            self._save_checkpoint("run_design", 1)

        if not self._should_skip_crew("run_design", 2):
            from src.crews.layer_05_diseno.agent_014_ui_consistency_guardian import crew as ui_guard
            self._run(ui_guard, "agent_014", "Validando consistencia UI",
                      "Consistencia UI aprobada.", inputs)
            self._save_checkpoint("run_design", 2)

        self._save_phase_complete("run_design")
        self._log("phase_complete", "run_design")

    # === PHASE 5: BOOTSTRAP ===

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
            from src.crews.layer_06_bootstrap.agent_015_scaffolding import crew as scaffold
            self._run(scaffold, "agent_015", "Generando estructura del proyecto",
                      "Proyecto scaffoldeado.", inputs)
            self._save_checkpoint("run_bootstrap", 0)

        if not self._should_skip_crew("run_bootstrap", 1):
            from src.crews.layer_08_datos.agent_019_dba import crew as dba
            self._run(dba, "agent_019", "Dise\u00f1ando esquema de base de datos",
                      "Esquema DB dise\u00f1ado.", inputs)
            self._save_checkpoint("run_bootstrap", 1)

        self._save_phase_complete("run_bootstrap")
        self._log("phase_complete", "run_bootstrap")

    # === PHASE 6: EXECUTION ===

    def run_execution(self):
        if self._should_skip_phase("run_execution"):
            return

        decision, comment = self._request_approval(
            "run_execution",
            "Fase Ejecuci\u00f3n: Generaci\u00f3n de c\u00f3digo, tests, code review.",
            {"agents": ["agent_016", "agent_017", "agent_018"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_execution", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Ejecuci\u00f3n]: {comment}"

        self.reporter.phase("Ejecuci\u00f3n", "Generaci\u00f3n de c\u00f3digo, tests, code review")
        self.state.current_phase = "execution"
        self._log("phase_start", "run_execution")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_execution", 0):
            from src.crews.layer_07_ejecucion.agent_016_code_generator import crew as codegen
            self._run(codegen, "agent_016", "Generando c\u00f3digo (backend + frontend)",
                      "C\u00f3digo generado.", inputs)
            self.state.prs_open += 1
            self._save_checkpoint("run_execution", 0)

        if not self._should_skip_crew("run_execution", 1):
            from src.crews.layer_07_ejecucion.agent_017_test_automation import crew as test_auto
            self._run(test_auto, "agent_017", "Creando y ejecutando tests",
                      "Tests completados.", inputs)
            self._save_checkpoint("run_execution", 1)

        if not self._should_skip_crew("run_execution", 2):
            from src.crews.layer_07_ejecucion.agent_018_code_reviewer import crew as reviewer
            self._run(reviewer, "agent_018", "Revisando c\u00f3digo (code review)",
                      "Code review completado.", inputs)
            self._save_checkpoint("run_execution", 2)

        self.state.stories_completed += 1
        self._save_phase_complete("run_execution")
        self._log("phase_complete", "run_execution")

    # === PHASE 7: CONTROL ===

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
            from src.crews.layer_09_control.agent_021_architecture_governance import crew as arch_gov
            self._run(arch_gov, "agent_021", "Validando gobernanza arquitect\u00f3nica",
                      "Governance OK.", inputs)
            self._save_checkpoint("run_control", 0)

        if not self._should_skip_crew("run_control", 1):
            from src.crews.layer_09_control.agent_022_drift_audit import crew as drift
            self._run(drift, "agent_022", "Auditando drift (plan vs realidad)",
                      "Drift audit completado.", inputs)
            self._save_checkpoint("run_control", 1)

        if not self._should_skip_crew("run_control", 2):
            from src.crews.layer_09_control.agent_023_security import crew as security
            self._run(security, "agent_023", "Escaneando vulnerabilidades de seguridad",
                      "Seguridad analizada.", inputs)
            self._save_checkpoint("run_control", 2)

        self._save_phase_complete("run_control")
        self._log("phase_complete", "run_control")

    # === PHASE 8: DELIVERY ===

    def run_delivery(self):
        if self._should_skip_phase("run_delivery"):
            return

        decision, comment = self._request_approval(
            "run_delivery",
            "Fase Entrega: CI/CD deploy y validaci\u00f3n de release.",
            {"agents": ["agent_025", "agent_026"]},
        )
        if decision == "rejected":
            self._log("phase_complete", "run_delivery", content="Skipped by user")
            return
        if decision == "modified" and comment:
            self.state.project_description += f"\n\n[Feedback Entrega]: {comment}"

        self.reporter.phase("Entrega", "CI/CD deploy y validaci\u00f3n de release")
        self.state.current_phase = "delivery"
        self._log("phase_start", "run_delivery")
        inputs = _get_crew_inputs(self.state)

        if not self._should_skip_crew("run_delivery", 0):
            from src.crews.layer_10_entrega.agent_025_cicd import crew as cicd
            self._run(cicd, "agent_025", "Desplegando a staging",
                      "Deploy completado.", inputs)
            self._save_checkpoint("run_delivery", 0)

        release_result = None
        if not self._should_skip_crew("run_delivery", 1):
            from src.crews.layer_10_entrega.agent_026_release_validation import crew as release_val
            release_result = self._run(release_val, "agent_026", "Validando release (GO/NO-GO)",
                                       "Release validada.", inputs)
            self._save_checkpoint("run_delivery", 1)

        self.state.release_ready = bool(release_result and "GO" in release_result)
        self.state.completed_phases.append(f"sprint_{self.state.current_sprint}")
        self._save_phase_complete("run_delivery")
        self._log("pipeline_complete", content="Pipeline completed successfully")
