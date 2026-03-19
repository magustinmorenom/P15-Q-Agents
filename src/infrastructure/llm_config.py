"""LLM configuration factory for Q-Agents.

- Opus 4.6: Complex reasoning agents (19 agents)
- Sonnet 4.6: Mechanical/synthesis agents (8 agents)
"""

from crewai import LLM


def get_opus_llm() -> LLM:
    """Get Claude Opus 4.6 LLM for complex reasoning agents."""
    return LLM(
        model="anthropic/claude-opus-4-6",
        temperature=0.7,
        max_tokens=8192,
        max_retries=5,
    )


def get_sonnet_llm() -> LLM:
    """Get Claude Sonnet 4.6 LLM for mechanical/synthesis agents."""
    return LLM(
        model="anthropic/claude-sonnet-4-6",
        temperature=0.3,
        max_tokens=4096,
        max_retries=5,
    )


# Agent-to-LLM mapping
AGENT_LLM_MAP: dict[str, str] = {
    # Sonnet 4.6 (mechanical/synthesis)
    "agent_001": "sonnet",  # Mission Control — monitoring daemon
    "agent_004": "sonnet",  # Project Manager — metrics/reporting
    "agent_010": "sonnet",  # Client Interface — message routing
    "agent_011": "sonnet",  # Backlog Manager — CRUD/normalization
    "agent_014": "sonnet",  # UI Consistency Guardian — pixel diff
    "agent_017": "sonnet",  # Test Automation — test generation
    "agent_022": "sonnet",  # Drift/Audit — comparison
    "agent_025": "sonnet",  # CI/CD — pipeline ops
    # All others: Opus 4.6
}


def get_llm_for_agent(agent_id: str) -> LLM:
    """Get the appropriate LLM for a given agent ID."""
    if AGENT_LLM_MAP.get(agent_id) == "sonnet":
        return get_sonnet_llm()
    return get_opus_llm()


# ── Monkey-patch: fix "assistant message prefill not supported" (Claude 4.6) ──
#
# CrewAI 1.10.1 handle_max_iterations_exceeded() sends a role="assistant" message
# as the last message before calling the LLM. Claude 4.6 rejects this (HTTP 400).
# Fix: send as role="user" instead.

import crewai.utilities.agent_utils as _agent_utils  # noqa: E402

_original_format_message = _agent_utils.format_message_for_llm


def _patched_handle_max_iterations_exceeded(
    formatted_answer, printer, i18n, messages, llm, callbacks, verbose=True,
):
    """Patched: sends force-final-answer as user message (not assistant)."""
    if verbose:
        printer.print(
            content="Maximum iterations reached. Requesting final answer.",
            color="yellow",
        )

    if formatted_answer and hasattr(formatted_answer, "text"):
        force_msg = formatted_answer.text + f"\n{i18n.errors('force_final_answer')}"
    else:
        force_msg = i18n.errors("force_final_answer")

    # KEY FIX: role="user" instead of role="assistant"
    messages.append(_original_format_message(force_msg, role="user"))

    answer = llm.call(messages, callbacks=callbacks)
    if answer is None or answer == "":
        raise ValueError("Invalid response from LLM call - None or empty.")

    formatted = _agent_utils.format_answer(answer=answer)
    if isinstance(formatted, _agent_utils.AgentFinish):
        return formatted
    return _agent_utils.AgentFinish(
        thought=formatted.thought, output=formatted.text, text=formatted.text,
    )


_agent_utils.handle_max_iterations_exceeded = _patched_handle_max_iterations_exceeded
