"""MockLLM — zero-cost template responses for pipeline flow validation.

Each agent gets a minimal but structurally valid response so the flow
can progress through all phases without calling any real LLM.
"""

from __future__ import annotations

from crewai import LLM


# Template responses per agent. Keys are agent_id substrings matched from task context.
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

# Default response for unknown agents
_DEFAULT_RESPONSE = "Task completed successfully. Mock output — no real LLM was called."


class MockLLM(LLM):
    """LLM that returns template responses without making API calls.

    This is a CrewAI LLM subclass that intercepts the call() method
    to return pre-defined responses, enabling zero-cost flow validation.
    """

    def __init__(self):
        # Initialize with a dummy model — we override call()
        super().__init__(model="openai/gpt-3.5-turbo", temperature=0, max_tokens=512)

    def call(self, messages, callbacks=None, available_functions=None):
        """Return a mock response based on message content."""
        # Try to identify which agent is calling based on message content
        msg_text = ""
        if messages:
            last = messages[-1]
            if isinstance(last, dict):
                msg_text = last.get("content", "")
            elif hasattr(last, "content"):
                msg_text = str(last.content)
            else:
                msg_text = str(last)

        # Match agent by looking for agent_id patterns in the message
        for agent_id, response in MOCK_RESPONSES.items():
            if agent_id in msg_text:
                return response

        # Try to match by common keywords
        msg_lower = msg_text.lower()
        if "stack" in msg_lower or "tecnolog" in msg_lower:
            return MOCK_RESPONSES["agent_005"]
        if "backlog" in msg_lower or "prioriz" in msg_lower:
            return MOCK_RESPONSES["agent_003"]
        if "sprint" in msg_lower or "planific" in msg_lower:
            return MOCK_RESPONSES["agent_004"]
        if "arquitectura" in msg_lower or "architecture" in msg_lower:
            return MOCK_RESPONSES["agent_006"]
        if "gap" in msg_lower or "brecha" in msg_lower:
            return MOCK_RESPONSES["agent_009"]
        if "test" in msg_lower:
            return MOCK_RESPONSES["agent_017"]
        if "security" in msg_lower or "seguridad" in msg_lower:
            return MOCK_RESPONSES["agent_023"]
        if "deploy" in msg_lower or "ci/cd" in msg_lower:
            return MOCK_RESPONSES["agent_025"]
        if "release" in msg_lower or "go/no-go" in msg_lower:
            return MOCK_RESPONSES["agent_026"]

        return _DEFAULT_RESPONSE
