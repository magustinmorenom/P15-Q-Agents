"""MockAnthropicClient — zero-cost template responses for pipeline flow validation.

Drop-in replacement for anthropic.Anthropic() that returns pre-defined responses
per agent, so the flow can progress through all phases without calling any real LLM.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# Template responses per agent. Keys are agent_id substrings matched from system prompt.
MOCK_RESPONSES: dict[str, str] = {
    "agent_005": """# Technology Stack Decision (SAD)
## Backend: Python 3.12 + FastAPI
## Frontend: React 19 + TypeScript + Tailwind CSS
## Database: PostgreSQL 16
## Infrastructure: Docker + GitHub Actions
Stack definido. Estándares de código establecidos.""",

    "agent_003": """# Product Backlog (WSJF Prioritized)
## US-001: Login de usuario (WSJF: 8.5) — Size: M
## US-002: Dashboard principal (WSJF: 7.2) — Size: L
## US-003: CRUD de entidades (WSJF: 6.8) — Size: M
Backlog priorizado con 3 historias.""",

    "agent_004": """# Sprint 1 Plan
- US-001: Login de usuario (5 pts)
- US-003: CRUD de entidades (3 pts)
Total: 8 story points. Capacidad: 10 pts.
Sprint planificado.""",

    "agent_007": """# Technology Evaluation Report
## Evaluación: FastAPI vs Django → FastAPI (async, performance)
## Evaluación: React vs Vue → React (ecosystem, TypeScript support)
## Evaluación: PostgreSQL vs MySQL → PostgreSQL (JSONB, extensions)
Evaluación completada.""",

    "agent_006": """# Solution Architecture Document (SAD)
## Bounded Contexts: Auth, Core, Reporting
## API Contracts: REST + OpenAPI 3.1
## Deployment: Containerized microservices
Arquitectura definida.""",

    "agent_008": """# Functional Analysis — Session SES-2026-03-19-001
## Module: general
## User Stories Identified: 5
## Business Rules Identified: 3
## Pending Items: 0
Análisis funcional completado.""",

    "agent_009": """# Gap Detection Report
## Gaps Found: 2 (LOW severity)
## GAP-001: Missing error handling spec (LOW)
## GAP-002: Pagination not specified (LOW)
No CRITICAL or HIGH gaps detected.""",

    "agent_011": """# Normalized Backlog
## Total Stories: 5
## Estimated: 5/5
## Ready for Sprint: 3/5
Backlog normalizado.""",

    "agent_012": """# UX Flows
## Flow 1: Login → Dashboard → Entity List
## Flow 2: Entity CRUD (Create → View → Edit → Delete)
## Wireframes: 4 screens
Flujos UX definidos.""",

    "agent_013": """# UI Specifications
## Design System: Tailwind-based components
## Color Palette: Blue primary, Gray neutral
## Typography: Inter, 4 sizes
## Components: 12 specified
Specs UI completadas.""",

    "agent_014": """# UI Consistency Report
## Violations: 0
## Warnings: 1 (minor spacing inconsistency)
## Score: 98/100
Consistencia UI aprobada.""",

    "agent_015": """# Project Scaffold Generated
## Structure: src/, tests/, docs/, config/
## Files Created: 15
## Configuration: pyproject.toml, tsconfig.json, docker-compose.yml
Proyecto scaffoldeado.""",

    "agent_019": """# Database Schema
## Tables: users, entities, audit_log
## Migrations: 001_initial.sql
## Indexes: 5 created
Esquema DB diseñado.""",

    "agent_016": """# Code Generation Complete
## Backend: 8 files (models, routes, services)
## Frontend: 12 files (components, hooks, pages)
## Tests: 6 test files generated
Código generado.""",

    "agent_017": """# Test Results
## Unit Tests: 15 passed, 0 failed
## Integration Tests: 5 passed, 0 failed
## Coverage: 78%
Tests completados.""",

    "agent_018": """# Code Review Complete
## Files Reviewed: 20
## Issues Found: 2 (minor)
## Approved: Yes
Code review completado.""",

    "agent_021": """# Architecture Governance Report
## Compliance: 95%
## Violations: 0 critical, 1 minor
## Recommendation: Proceed
Governance OK.""",

    "agent_022": """# Drift Audit Report
## Plan vs Reality: 92% aligned
## Deviations: 2 minor (naming conventions)
## Action Required: None
Drift audit completado.""",

    "agent_023": """# Security Scan Results
## Vulnerabilities: 0 critical, 0 high, 1 medium
## OWASP Top 10: All clear
## Recommendation: Proceed with medium fix
Seguridad analizada.""",

    "agent_025": """# CI/CD Pipeline Configured
## Stages: lint → test → build → deploy
## Environment: staging
## Status: Deployed successfully
Deploy completado.""",

    "agent_026": """# Release Validation — GO
## Smoke Tests: Passed
## Performance: Within SLA
## Security: Approved
## Decision: GO for release
Release validada. GO.""",
}

_DEFAULT_RESPONSE = "Task completed successfully. Mock output — no real LLM was called."


# ── Mock response objects matching anthropic.types.Message shape ──────────


@dataclass
class MockUsage:
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class MockTextBlock:
    text: str
    type: str = "text"


@dataclass
class MockMessage:
    content: list = field(default_factory=list)
    stop_reason: str = "end_turn"
    usage: MockUsage = field(default_factory=MockUsage)
    model: str = "mock/template"
    id: str = "mock_msg_001"
    role: str = "assistant"
    type: str = "message"


# ── Mock client ──────────────────────────────────────────────────────────


def _extract_agent_id(system: str, messages: list) -> str | None:
    """Try to find an agent_XXX pattern in system prompt or messages."""
    # Check system prompt first
    for agent_id in MOCK_RESPONSES:
        if agent_id in system:
            return agent_id

    # Check last user message
    if messages:
        last = messages[-1]
        content = ""
        if isinstance(last, dict):
            content = str(last.get("content", ""))
        else:
            content = str(last)
        for agent_id in MOCK_RESPONSES:
            if agent_id in content:
                return agent_id

    return None


def _match_by_keywords(system: str, messages: list) -> str:
    """Fallback: match by keywords in system + messages."""
    combined = system.lower()
    if messages:
        last = messages[-1]
        if isinstance(last, dict):
            combined += " " + str(last.get("content", "")).lower()

    if "stack" in combined or "tecnolog" in combined:
        return MOCK_RESPONSES["agent_005"]
    if "backlog" in combined or "prioriz" in combined:
        return MOCK_RESPONSES["agent_003"]
    if "sprint" in combined or "planific" in combined:
        return MOCK_RESPONSES["agent_004"]
    if "arquitectura" in combined or "architecture" in combined:
        return MOCK_RESPONSES["agent_006"]
    if "gap" in combined or "brecha" in combined:
        return MOCK_RESPONSES["agent_009"]
    if "test" in combined:
        return MOCK_RESPONSES["agent_017"]
    if "security" in combined or "seguridad" in combined:
        return MOCK_RESPONSES["agent_023"]
    if "deploy" in combined or "ci/cd" in combined:
        return MOCK_RESPONSES["agent_025"]
    if "release" in combined or "go/no-go" in combined:
        return MOCK_RESPONSES["agent_026"]

    return _DEFAULT_RESPONSE


class _MockMessages:
    """Mimics anthropic.Anthropic().messages interface."""

    @staticmethod
    def create(model: str, system: str = "", messages: list | None = None, **kwargs) -> MockMessage:
        messages = messages or []
        agent_id = _extract_agent_id(system, messages)
        if agent_id:
            text = MOCK_RESPONSES[agent_id]
        else:
            text = _match_by_keywords(system, messages)

        return MockMessage(
            content=[MockTextBlock(text=text)],
            usage=MockUsage(input_tokens=100, output_tokens=50),
        )


class MockAnthropicClient:
    """Drop-in replacement for anthropic.Anthropic() in mock mode."""

    messages = _MockMessages()
