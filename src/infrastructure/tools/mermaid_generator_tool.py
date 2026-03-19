"""Mermaid diagram generator tool."""

from pathlib import Path

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class MermaidGeneratorInput(BaseModel):
    diagram_type: str = Field(description="Diagram type: flowchart, sequence, class, er, gantt, c4")
    content: str = Field(description="Mermaid diagram content (the code between ```mermaid and ```)")
    output_path: str | None = Field(default=None, description="Optional path to save the .mmd file")


class MermaidGeneratorTool(BaseTool):
    name: str = "mermaid_generator"
    description: str = "Generate Mermaid diagram markup. Optionally saves to .mmd file."
    args_schema: type[BaseModel] = MermaidGeneratorInput

    def _run(
        self, diagram_type: str, content: str, output_path: str | None = None
    ) -> str:
        # Validate diagram type
        valid_types = {"flowchart", "sequence", "class", "er", "gantt", "c4", "graph", "stateDiagram"}
        if diagram_type not in valid_types:
            return f"Error: Invalid diagram type. Use one of: {', '.join(valid_types)}"

        diagram = content.strip()

        if output_path:
            path = Path(output_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(diagram, encoding="utf-8")
            return f"Diagram saved to {output_path}\n\n```mermaid\n{diagram}\n```"

        return f"```mermaid\n{diagram}\n```"
