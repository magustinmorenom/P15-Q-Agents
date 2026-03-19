"""LLM configuration for Q-Agents — Anthropic SDK direct.

No monkey-patches needed. We control the message format directly.

- Opus 4.6: Complex reasoning agents (17 agents)
- Sonnet 4.6: Mechanical/synthesis agents (10 agents)
- Dry-run: Haiku 4.5 (cheap, native Anthropic — no Ollama needed)
- Mock: Template responses, no LLM calls
"""

from __future__ import annotations

from typing import Any

import anthropic


# Agent-to-LLM mapping — source of truth from crew.py files
AGENT_LLM_MAP: dict[str, str] = {
    # Sonnet 4.6 (mechanical/synthesis)
    "agent_001": "sonnet",  # Mission Control — monitoring daemon
    "agent_004": "sonnet",  # Project Manager — metrics/reporting
    "agent_007": "sonnet",  # Technology Evaluation — research/benchmarks
    "agent_010": "sonnet",  # Client Interface — message routing
    "agent_011": "sonnet",  # Backlog Manager — CRUD/normalization
    "agent_015": "sonnet",  # Scaffolding — project bootstrap
    "agent_020": "sonnet",  # Refactor — code smell detection
    "agent_025": "sonnet",  # CI/CD — pipeline ops
    "agent_026": "sonnet",  # Release Validation — go/no-go
    "agent_027": "sonnet",  # Context Manager — document routing
    # All others: Opus 4.6
}


def get_client(mode: str = "normal") -> Any:
    """Get an Anthropic client (or mock) based on pipeline mode.

    Uses ANTHROPIC_API_KEY from environment for real modes.
    """
    if mode == "mock":
        from src.infrastructure.llm.mock_provider import MockAnthropicClient
        return MockAnthropicClient()
    if mode == "gemini":
        from src.infrastructure.llm.gemini_provider import GeminiClient
        return GeminiClient()
    return anthropic.Anthropic()


def get_model_config(agent_id: str, mode: str = "normal") -> dict:
    """Get model/temperature/max_tokens for an agent.

    Returns a dict suitable for unpacking into AgentRunner().
    """
    if mode == "mock":
        # Mock mode: config doesn't matter, but keep structure consistent
        return {"model": "mock/template", "temperature": 0.0, "max_tokens": 1024}
    if mode == "dry_run":
        return {"model": "claude-haiku-4-5-20251001", "temperature": 0.3, "max_tokens": 2048}
    if mode == "gemini":
        return {"model": "gemini-2.5-flash-lite", "temperature": 0.7, "max_tokens": 8192}
    if AGENT_LLM_MAP.get(agent_id) == "sonnet":
        return {"model": "claude-sonnet-4-6", "temperature": 0.3, "max_tokens": 4096}
    return {"model": "claude-opus-4-6", "temperature": 0.7, "max_tokens": 8192}
