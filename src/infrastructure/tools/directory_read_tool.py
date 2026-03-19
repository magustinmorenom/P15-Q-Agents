"""Directory reading tool for agents."""

from pathlib import Path

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class DirectoryReadInput(BaseModel):
    directory: str = Field(description="Path to the directory to list")
    pattern: str = Field(default="*", description="Glob pattern to filter files")
    recursive: bool = Field(default=False, description="Whether to search recursively")


class DirectoryReadTool(BaseTool):
    name: str = "directory_read"
    description: str = "List files in a directory, optionally filtered by glob pattern."
    args_schema: type[BaseModel] = DirectoryReadInput

    def _run(self, directory: str, pattern: str = "*", recursive: bool = False) -> str:
        path = Path(directory)
        if not path.exists():
            return f"Error: Directory not found: {directory}"
        if not path.is_dir():
            return f"Error: Not a directory: {directory}"

        glob_fn = path.rglob if recursive else path.glob
        files = sorted(glob_fn(pattern))
        if not files:
            return f"No files matching '{pattern}' in {directory}"

        lines = []
        for f in files[:100]:  # Limit to 100 entries
            prefix = "📁" if f.is_dir() else "📄"
            rel = f.relative_to(path)
            lines.append(f"{prefix} {rel}")

        return "\n".join(lines)
