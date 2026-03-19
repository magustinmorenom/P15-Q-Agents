"""Figma MCP tool — stub for design system integration."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class FigmaMCPInput(BaseModel):
    action: str = Field(description="Action: 'get_design', 'get_screenshot', 'get_components', 'get_tokens'")
    file_key: str | None = Field(default=None, description="Figma file key")
    node_id: str | None = Field(default=None, description="Figma node ID")


class FigmaMCPTool(BaseTool):
    name: str = "figma_mcp"
    description: str = "Interface with Figma designs via MCP. Get design context, screenshots, components, and tokens."
    args_schema: type[BaseModel] = FigmaMCPInput

    def _run(
        self, action: str, file_key: str | None = None, node_id: str | None = None
    ) -> str:
        # Stub — will integrate with Figma MCP server
        if action == "get_design":
            return f"[Stub] Would fetch design context for file={file_key} node={node_id}"
        elif action == "get_screenshot":
            return f"[Stub] Would capture screenshot for file={file_key} node={node_id}"
        elif action == "get_components":
            return f"[Stub] Would list components from file={file_key}"
        elif action == "get_tokens":
            return f"[Stub] Would extract design tokens from file={file_key}"
        return f"Unknown action: {action}"
