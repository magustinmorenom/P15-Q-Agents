"""GeminiClient — Adapter that maps Anthropic's client.messages.create() interface
to Google GenAI SDK, so AgentRunner works transparently with Gemini models.

Usage:
    client = GeminiClient()
    response = client.messages.create(model="gemini-2.5-flash-lite", system="...", messages=[...])
    # response.content, response.stop_reason, response.usage — same shape as Anthropic
"""

from __future__ import annotations

import os
import uuid
from dataclasses import dataclass, field
from typing import Any

from google import genai
from google.genai import types as genai_types


# ── Response dataclasses matching Anthropic shape ─────────────────────────


@dataclass
class GeminiUsage:
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class GeminiTextBlock:
    text: str
    type: str = "text"


@dataclass
class GeminiToolUseBlock:
    id: str
    name: str
    input: dict
    type: str = "tool_use"


@dataclass
class GeminiMessage:
    content: list = field(default_factory=list)
    stop_reason: str = "end_turn"
    usage: GeminiUsage = field(default_factory=GeminiUsage)
    model: str = "gemini-2.5-flash-lite"
    id: str = field(default_factory=lambda: f"gemini_{uuid.uuid4().hex[:12]}")
    role: str = "assistant"
    type: str = "message"


# ── Translation helpers ───────────────────────────────────────────────────


def _translate_messages(messages: list[dict]) -> list[genai_types.Content]:
    """Convert Anthropic-style messages to Gemini contents."""
    contents: list[genai_types.Content] = []
    for msg in messages:
        role = "user" if msg.get("role") == "user" else "model"

        raw_content = msg.get("content", "")

        # Simple text message
        if isinstance(raw_content, str):
            contents.append(genai_types.Content(role=role, parts=[genai_types.Part(text=raw_content)]))
            continue

        # Structured content (list of blocks)
        parts: list[genai_types.Part] = []
        for block in raw_content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(genai_types.Part(text=block["text"]))
                elif block.get("type") == "tool_use":
                    parts.append(genai_types.Part(
                        function_call=genai_types.FunctionCall(
                            name=block["name"],
                            args=block.get("input", {}),
                        )
                    ))
                elif block.get("type") == "tool_result":
                    result_content = block.get("content", "")
                    if isinstance(result_content, list):
                        result_content = " ".join(
                            b.get("text", "") for b in result_content if isinstance(b, dict)
                        )
                    parts.append(genai_types.Part(
                        function_response=genai_types.FunctionResponse(
                            name=block.get("tool_use_id", "unknown"),
                            response={"result": str(result_content)},
                        )
                    ))
            elif hasattr(block, "type"):
                # Anthropic dataclass blocks
                if block.type == "text":
                    parts.append(genai_types.Part(text=block.text))
                elif block.type == "tool_use":
                    parts.append(genai_types.Part(
                        function_call=genai_types.FunctionCall(
                            name=block.name,
                            args=block.input if isinstance(block.input, dict) else {},
                        )
                    ))
                elif block.type == "tool_result":
                    content_val = getattr(block, "content", "")
                    parts.append(genai_types.Part(
                        function_response=genai_types.FunctionResponse(
                            name=getattr(block, "tool_use_id", "unknown"),
                            response={"result": str(content_val)},
                        )
                    ))

        if parts:
            contents.append(genai_types.Content(role=role, parts=parts))

    return contents


def _clean_schema(schema: Any) -> Any:
    """Recursively strip fields that Gemini doesn't accept in JSON schemas.

    Gemini function declarations only support a subset of JSON Schema:
    type, properties, required, items, enum, description, nullable, format.
    Fields like additionalProperties, title, default, $defs, allOf, anyOf, etc. are rejected.
    """
    if not isinstance(schema, dict):
        return schema

    # Keys accepted by Gemini's function declaration schema
    _ALLOWED_KEYS = {
        "type", "properties", "required", "items", "enum",
        "description", "nullable", "format",
    }

    cleaned: dict = {}
    for key, value in schema.items():
        if key not in _ALLOWED_KEYS:
            continue
        if key == "properties" and isinstance(value, dict):
            cleaned["properties"] = {
                prop_name: _clean_schema(prop_val)
                for prop_name, prop_val in value.items()
            }
        elif key == "items" and isinstance(value, dict):
            cleaned["items"] = _clean_schema(value)
        else:
            cleaned[key] = value

    # Convert anyOf/oneOf nullable patterns to simple nullable type
    # Pydantic generates: {"anyOf": [{"type": "string"}, {"type": "null"}]}
    if "anyOf" in schema and not cleaned.get("type"):
        any_of = schema["anyOf"]
        non_null = [s for s in any_of if isinstance(s, dict) and s.get("type") != "null"]
        has_null = any(isinstance(s, dict) and s.get("type") == "null" for s in any_of)
        if non_null:
            base = _clean_schema(non_null[0])
            if has_null:
                base["nullable"] = True
            cleaned.update(base)

    return cleaned


def _translate_tools(tools: list[dict] | None) -> list[genai_types.Tool] | None:
    """Convert Anthropic tool schemas to Gemini function declarations."""
    if not tools:
        return None

    declarations: list[genai_types.FunctionDeclaration] = []
    for tool in tools:
        schema = tool.get("input_schema", {})
        clean_schema = _clean_schema(schema)
        declarations.append(genai_types.FunctionDeclaration(
            name=tool["name"],
            description=tool.get("description", ""),
            parameters=clean_schema if clean_schema.get("properties") else None,
        ))

    return [genai_types.Tool(function_declarations=declarations)] if declarations else None


def _translate_response(response: Any, model: str) -> GeminiMessage:
    """Convert Gemini response to Anthropic-shaped GeminiMessage."""
    content_blocks: list = []
    has_tool_call = False

    if response.candidates:
        candidate = response.candidates[0]
        for part in candidate.content.parts:
            if part.function_call:
                has_tool_call = True
                content_blocks.append(GeminiToolUseBlock(
                    id=f"toolu_{uuid.uuid4().hex[:12]}",
                    name=part.function_call.name,
                    input=dict(part.function_call.args) if part.function_call.args else {},
                ))
            elif part.text:
                content_blocks.append(GeminiTextBlock(text=part.text))

    # Token usage
    usage = GeminiUsage()
    if hasattr(response, "usage_metadata") and response.usage_metadata:
        usage.input_tokens = getattr(response.usage_metadata, "prompt_token_count", 0) or 0
        usage.output_tokens = getattr(response.usage_metadata, "candidates_token_count", 0) or 0

    return GeminiMessage(
        content=content_blocks,
        stop_reason="tool_use" if has_tool_call else "end_turn",
        usage=usage,
        model=model,
    )


# ── Client adapter ────────────────────────────────────────────────────────


class _GeminiMessages:
    """Mimics anthropic.Anthropic().messages interface."""

    def __init__(self) -> None:
        api_key = os.environ.get("GOOGLE_API_KEY", "")
        self._client = genai.Client(api_key=api_key)

    def create(
        self,
        model: str,
        system: str = "",
        messages: list | None = None,
        tools: list | None = None,
        max_tokens: int = 8192,
        temperature: float = 0.7,
        **kwargs: Any,
    ) -> GeminiMessage:
        messages = messages or []

        contents = _translate_messages(messages)
        gemini_tools = _translate_tools(tools)

        config = genai_types.GenerateContentConfig(
            system_instruction=system if system else None,
            temperature=temperature,
            max_output_tokens=max_tokens,
            tools=gemini_tools,
        )

        response = self._client.models.generate_content(
            model=model,
            contents=contents,
            config=config,
        )

        return _translate_response(response, model)


class GeminiClient:
    """Drop-in replacement for anthropic.Anthropic() that routes to Gemini."""

    def __init__(self) -> None:
        self.messages = _GeminiMessages()
