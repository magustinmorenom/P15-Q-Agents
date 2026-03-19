"""BaseTool — drop-in replacement for crewai.tools.BaseTool.

Same interface: name, description, args_schema, _run(). Adds to_anthropic_schema()
for direct use with the Anthropic SDK messages API.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel


class BaseTool(ABC, BaseModel):
    """Base class for all agent tools."""

    name: str
    description: str
    args_schema: type[BaseModel]

    model_config = {"arbitrary_types_allowed": True}

    @abstractmethod
    def _run(self, **kwargs) -> str:
        """Execute the tool with the given arguments."""
        ...

    def to_anthropic_schema(self) -> dict:
        """Convert to Anthropic API tools= format."""
        schema = self.args_schema.model_json_schema()
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": schema,
        }
