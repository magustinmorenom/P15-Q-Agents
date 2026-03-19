"""QAgentsFlow — Main pipeline orchestrating all 27 agents via CrewAI Flow."""

from __future__ import annotations

import time
import traceback
from typing import TYPE_CHECKING, Protocol

from anthropic import APIStatusError, APITimeoutError, RateLimitError

from crewai.flow.flow import Flow, listen, router, start

from src.infrastructure.llm_config import AGENT_LLM_MAP
from src.state import FlowState

if TYPE_CHECKING:
    pass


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


# ── Helpers ───────────────────────────────────────────────────────────────────

def _get_crew_inputs(state: FlowState) -> dict:
    """Build the inputs dict passed to every crew kickoff."""
    return {
        "project_name": state.project_name,
        "project_description": state.project_description,
        # Template variables used by specific crews
        "modulo": "general",  # agent_008, agent_009 tasks.yaml
        "module_name": "core",  # agent_015 tasks.yaml
    }


def _run_crew(
    crew_class: type,
    agent_id: str,
    task_desc: str,
    done_msg: str,
    reporter: PipelineReporter,
    inputs: dict,
) -> str | None:
    """Instantiate a crew, run kickoff, report progress. Returns raw result string.

    Retries up to MAX_CREW_RETRIES times on transient API errors (529, timeout,
    rate limit) with exponential backoff.
    """
    # Check pause/stop before starting each crew
    from src.api.pipeline_runner import check_pipeline_control
    check_pipeline_control()  # blocks if paused, raises PipelineStopped if stopped

    reporter.agent_start(agent_id, task_desc)
    for attempt in range(1, MAX_CREW_RETRIES + 1):
        try:
            t0 = time.monotonic()
            crew_instance = crew_class()
            crew_obj = crew_instance.crew()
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

    # === PHASE 0: INITIALIZATION ===

    @start()
    def initialize(self):
        self.reporter.phase("Inicialización", "Activando daemons (Mission Control, Orchestrator, Context Manager)")
        self.state.current_phase = "initializing"
        self.state.active_agents = ["agent_001", "agent_002", "agent_027"]

        for aid, task_desc, done_msg in [
            ("agent_001", "Monitoreo del pipeline", "Mission Control activado."),
            ("agent_002", "Coordinación de agentes", "Orchestrator listo."),
            ("agent_027", "Gestión de contexto", "Context Manager inicializado."),
        ]:
            self.reporter.agent_start(aid, task_desc)
            self.reporter.agent_done(aid, done_msg)

        self.state.current_phase = "ready"

    # === PHASE 1: GOVERNANCE SETUP ===

    @listen("initialize")
    def setup_governance(self):
        self.reporter.phase("Gobierno", "CTO define stack, PO prioriza backlog, PM planifica sprint")
        self.state.current_phase = "governance"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_02_gobierno.agent_005_cto_architect.crew import CTOArchitectCrew
        _run_crew(CTOArchitectCrew, "agent_005", "Definiendo stack tecnológico y estándares",
                  "Stack y estándares definidos.", self.reporter, inputs)

        from src.crews.layer_02_gobierno.agent_003_product_owner.crew import ProductOwnerCrew
        _run_crew(ProductOwnerCrew, "agent_003", "Priorizando backlog con WSJF",
                  "Backlog priorizado.", self.reporter, inputs)

        from src.crews.layer_02_gobierno.agent_004_project_manager.crew import ProjectManagerCrew
        _run_crew(ProjectManagerCrew, "agent_004", "Planificando Sprint 1",
                  "Sprint 1 planificado.", self.reporter, inputs)

        self.state.current_sprint = 1

    # === PHASE 2: SOLUTION ARCHITECTURE ===

    @listen("setup_governance")
    def design_solution(self):
        self.reporter.phase("Solución", "Evaluación tecnológica y arquitectura de solución")
        self.state.current_phase = "solution"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_03_solucion.agent_007_technology_evaluation.crew import TechnologyEvaluationCrew
        _run_crew(TechnologyEvaluationCrew, "agent_007", "Evaluando tecnologías",
                  "Evaluación tecnológica completada.", self.reporter, inputs)

        from src.crews.layer_03_solucion.agent_006_solution_architect.crew import SolutionArchitectCrew
        _run_crew(SolutionArchitectCrew, "agent_006", "Diseñando arquitectura (SAD, contratos, bounded contexts)",
                  "Arquitectura definida.", self.reporter, inputs)

    # === PHASE 3: DISCOVERY ===

    @listen("design_solution")
    def run_discovery(self):
        self.reporter.phase("Discovery", "Análisis funcional, gaps, backlog")
        self.state.current_phase = "discovery"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_04_discovery.agent_008_functional_analyst.crew import FunctionalAnalystCrew
        _run_crew(FunctionalAnalystCrew, "agent_008", "Elicitando historias de usuario",
                  "Análisis funcional completado.", self.reporter, inputs)

        from src.crews.layer_04_discovery.agent_009_gap_detection.crew import GapDetectionCrew
        gap_result = _run_crew(GapDetectionCrew, "agent_009", "Detectando gaps en requerimientos",
                               "Detección de gaps finalizada.", self.reporter, inputs)
        self.state.has_gaps = bool(gap_result and ("CRITICAL" in gap_result or "HIGH" in gap_result))

        from src.crews.layer_04_discovery.agent_011_backlog_manager.crew import BacklogManagerCrew
        _run_crew(BacklogManagerCrew, "agent_011", "Normalizando backlog",
                  "Backlog normalizado.", self.reporter, inputs)

    # === PHASE 4: DESIGN ===

    @listen("run_discovery")
    def run_design(self):
        """Design phase — skip if gaps detected (router not needed for simplicity)."""
        if self.state.has_gaps:
            # Resolve gaps first
            inputs = _get_crew_inputs(self.state)
            from src.crews.layer_04_discovery.agent_010_client_interface.crew import ClientInterfaceCrew
            _run_crew(ClientInterfaceCrew, "agent_010", "Resolviendo gaps con cliente",
                      "Gaps resueltos.", self.reporter, inputs)
            self.state.has_gaps = False

        self.reporter.phase("Diseño", "UX flows, UI specs, validación de consistencia")
        self.state.current_phase = "design"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_05_diseno.agent_012_ux_agent.crew import UXAgentCrew
        _run_crew(UXAgentCrew, "agent_012", "Diseñando flujos UX y wireframes",
                  "Flujos UX definidos.", self.reporter, inputs)

        from src.crews.layer_05_diseno.agent_013_ui_agent.crew import UIAgentCrew
        _run_crew(UIAgentCrew, "agent_013", "Creando especificaciones UI de alta fidelidad",
                  "Specs UI completadas.", self.reporter, inputs)

        from src.crews.layer_05_diseno.agent_014_ui_consistency_guardian.crew import UIConsistencyGuardianCrew
        _run_crew(UIConsistencyGuardianCrew, "agent_014", "Validando consistencia UI",
                  "Consistencia UI aprobada.", self.reporter, inputs)

    # === PHASE 5: BOOTSTRAP ===

    @listen("run_design")
    def run_bootstrap(self):
        self.reporter.phase("Bootstrap", "Scaffolding del proyecto y esquema de base de datos")
        self.state.current_phase = "bootstrap"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_06_bootstrap.agent_015_scaffolding.crew import ScaffoldingCrew
        _run_crew(ScaffoldingCrew, "agent_015", "Generando estructura del proyecto",
                  "Proyecto scaffoldeado.", self.reporter, inputs)

        from src.crews.layer_08_datos.agent_019_dba.crew import DBACrew
        _run_crew(DBACrew, "agent_019", "Diseñando esquema de base de datos",
                  "Esquema DB diseñado.", self.reporter, inputs)

    # === PHASE 6: EXECUTION ===

    @listen("run_bootstrap")
    def run_execution(self):
        self.reporter.phase("Ejecución", "Generación de código, tests, code review")
        self.state.current_phase = "execution"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_07_ejecucion.agent_016_code_generator.crew import CodeGeneratorCrew
        _run_crew(CodeGeneratorCrew, "agent_016", "Generando código (backend + frontend)",
                  "Código generado.", self.reporter, inputs)
        self.state.prs_open += 1

        from src.crews.layer_07_ejecucion.agent_017_test_automation.crew import TestAutomationCrew
        _run_crew(TestAutomationCrew, "agent_017", "Creando y ejecutando tests",
                  "Tests completados.", self.reporter, inputs)

        from src.crews.layer_07_ejecucion.agent_018_code_reviewer.crew import CodeReviewerCrew
        _run_crew(CodeReviewerCrew, "agent_018", "Revisando código (code review)",
                  "Code review completado.", self.reporter, inputs)

        self.state.stories_completed += 1

    # === PHASE 7: CONTROL ===

    @listen("run_execution")
    def run_control(self):
        self.reporter.phase("Control", "Governance, drift audit, seguridad")
        self.state.current_phase = "control"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_09_control.agent_021_architecture_governance.crew import ArchitectureGovernanceCrew
        _run_crew(ArchitectureGovernanceCrew, "agent_021", "Validando gobernanza arquitectónica",
                  "Governance OK.", self.reporter, inputs)

        from src.crews.layer_09_control.agent_022_drift_audit.crew import DriftAuditCrew
        _run_crew(DriftAuditCrew, "agent_022", "Auditando drift (plan vs realidad)",
                  "Drift audit completado.", self.reporter, inputs)

        from src.crews.layer_09_control.agent_023_security.crew import SecurityCrew
        _run_crew(SecurityCrew, "agent_023", "Escaneando vulnerabilidades de seguridad",
                  "Seguridad analizada.", self.reporter, inputs)

    # === PHASE 8: DELIVERY ===

    @listen("run_control")
    def run_delivery(self):
        self.reporter.phase("Entrega", "CI/CD deploy y validación de release")
        self.state.current_phase = "delivery"
        inputs = _get_crew_inputs(self.state)

        from src.crews.layer_10_entrega.agent_025_cicd.crew import CICDCrew
        _run_crew(CICDCrew, "agent_025", "Desplegando a staging",
                  "Deploy completado.", self.reporter, inputs)

        from src.crews.layer_10_entrega.agent_026_release_validation.crew import ReleaseValidationCrew
        release_result = _run_crew(ReleaseValidationCrew, "agent_026", "Validando release (GO/NO-GO)",
                                   "Release validada.", self.reporter, inputs)

        self.state.release_ready = bool(release_result and "GO" in release_result)
        self.state.completed_phases.append(f"sprint_{self.state.current_sprint}")
