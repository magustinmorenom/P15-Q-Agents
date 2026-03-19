"""AgentRunner — ReAct loop using the Anthropic SDK directly.

Replaces CrewAI's Agent + Crew + kickoff() with a simple tool-use loop.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

import anthropic

from src.infrastructure.agents.base_tool import BaseTool

if TYPE_CHECKING:
    from src.infrastructure.agents.callbacks import AgentCallbacks

logger = logging.getLogger(__name__)


class AgentRunner:
    """Execute a ReAct agent loop: system prompt + task → tool loop → final answer."""

    def __init__(
        self,
        client: Any,
        model: str,
        temperature: float,
        max_tokens: int,
        max_iter: int = 10,
    ):
        self.client = client
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_iter = max_iter

    def run(
        self,
        system_prompt: str,
        task_prompt: str,
        tools: list[BaseTool],
        callbacks: AgentCallbacks | None = None,
    ) -> str:
        """Execute the agent: system + task → tool loop → final text response."""
        tool_schemas = [t.to_anthropic_schema() for t in tools]
        tool_map = {t.name: t for t in tools}
        messages: list[dict] = [{"role": "user", "content": task_prompt}]

        for iteration in range(self.max_iter):
            if callbacks:
                callbacks.on_llm_start(iteration)

            create_kwargs: dict[str, Any] = {
                "model": self.model,
                "system": system_prompt,
                "messages": messages,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
            }
            if tool_schemas:
                create_kwargs["tools"] = tool_schemas

            response = self.client.messages.create(**create_kwargs)

            if callbacks:
                callbacks.on_llm_complete(response)

            # If no tool_use blocks, we have the final answer
            if response.stop_reason == "end_turn":
                return self._extract_text(response)

            # Process tool calls
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool = tool_map.get(block.name)
                    if callbacks:
                        callbacks.on_tool_start(block.name, block.input)
                    try:
                        if tool:
                            result = tool._run(**block.input)
                        else:
                            result = f"Error: Unknown tool '{block.name}'"
                    except Exception as e:
                        result = f"Error: {e}"
                        logger.warning("Tool %s failed: %s", block.name, e)
                    if callbacks:
                        callbacks.on_tool_complete(block.name, result)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(result),
                    })

            # Append assistant message + tool results
            messages.append({"role": "assistant", "content": response.content})
            messages.append({"role": "user", "content": tool_results})

        # Max iterations reached: request final answer without tools
        messages.append({
            "role": "user",
            "content": (
                "Has alcanzado el límite de iteraciones. "
                "Responde con tu mejor resultado final ahora."
            ),
        })
        response = self.client.messages.create(
            model=self.model,
            system=system_prompt,
            messages=messages,
            max_tokens=self.max_tokens,
        )
        return self._extract_text(response)

    @staticmethod
    def _extract_text(response: Any) -> str:
        """Extract concatenated text from response content blocks."""
        return "".join(b.text for b in response.content if hasattr(b, "text"))
