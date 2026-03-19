"""LLM configuration factory for Q-Agents.

- Opus 4.6: Complex reasoning agents (19 agents)
- Sonnet 4.6: Mechanical/synthesis agents (8 agents)
- Dry-run: Cheap LLM (Ollama local or Gemini Flash)
- Mock: Template responses, no LLM calls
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


def get_cheap_llm() -> LLM:
    """Get a cheap LLM for dry-run mode (validate quality with low cost)."""
    # Ollama local first, Gemini Flash as alternative
    # Set OLLAMA_API_BASE or GEMINI_API_KEY env vars as needed
    return LLM(
        model="ollama/llama3.1",
        temperature=0.3,
        max_tokens=2048,
    )


def get_mock_llm() -> LLM:
    """Get a mock LLM that returns template responses (zero cost)."""
    from src.infrastructure.llm.mock_provider import MockLLM
    return MockLLM()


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


def get_llm_for_agent(agent_id: str, mode: str = "normal") -> LLM:
    """Get the appropriate LLM for a given agent ID and pipeline mode."""
    if mode == "mock":
        return get_mock_llm()
    if mode == "dry_run":
        return get_cheap_llm()
    # normal mode: use agent-specific mapping
    if AGENT_LLM_MAP.get(agent_id) == "sonnet":
        return get_sonnet_llm()
    return get_opus_llm()


# ══════════════════════════════════════════════════════════════════════════════
# Monkey-patches for Claude 4.6 compatibility with CrewAI 1.10.1
#
# Claude 4.6 broke assistant message prefill (HTTP 400). CrewAI has multiple
# code paths that produce invalid message sequences for Claude 4.6:
#
#   1. handle_max_iterations_exceeded() appends role="assistant" as last msg
#   2. _append_message() defaults to role="assistant", can create consecutive
#      assistant messages
#   3. The Anthropic formatter doesn't merge consecutive assistant messages
#      or ensure the last message is role="user"
#
# These patches fix all three. Remove when CrewAI merges PR #4956.
# ══════════════════════════════════════════════════════════════════════════════

import crewai.utilities.agent_utils as _agent_utils  # noqa: E402
import crewai.agents.crew_agent_executor as _crew_executor  # noqa: E402
import crewai.llms.providers.anthropic.completion as _anthropic_comp  # noqa: E402

_original_format_message = _agent_utils.format_message_for_llm


# ── Patch 1: handle_max_iterations_exceeded ──────────────────────────────────
# Send force-final-answer as role="user" instead of role="assistant"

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
_crew_executor.handle_max_iterations_exceeded = _patched_handle_max_iterations_exceeded


# ── Patch 2: Anthropic formatter — fix consecutive assistant + trailing assistant ─
# Wraps _format_messages_for_anthropic to:
#   a) Merge consecutive same-role messages (join text with \n\n)
#   b) If last message is assistant, append synthetic user message
# This is the defense-in-depth layer that catches ALL edge cases.

_AnthropicCompletion = _anthropic_comp.AnthropicCompletion
_original_format = _AnthropicCompletion._format_messages_for_anthropic


def _patched_format_messages_for_anthropic(self, messages):
    """Wrap the original formatter to fix Claude 4.6 message constraints."""
    formatted_messages, system_message = _original_format(self, messages)

    if not formatted_messages:
        return formatted_messages, system_message

    # (a) Merge consecutive same-role messages
    merged = [formatted_messages[0]]
    for msg in formatted_messages[1:]:
        prev = merged[-1]
        if msg["role"] == prev["role"] and msg["role"] in ("user", "assistant"):
            # Only merge if both have simple string content
            prev_content = prev.get("content", "")
            cur_content = msg.get("content", "")
            if isinstance(prev_content, str) and isinstance(cur_content, str):
                prev["content"] = prev_content + "\n\n" + cur_content
                continue
        merged.append(msg)

    # (b) If last message is assistant, append synthetic user message
    if merged[-1]["role"] == "assistant":
        merged.append({"role": "user", "content": "Please continue."})

    return merged, system_message


_AnthropicCompletion._format_messages_for_anthropic = _patched_format_messages_for_anthropic
