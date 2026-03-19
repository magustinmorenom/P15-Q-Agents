"""File writing tool for agents — with project root isolation."""

import os
from pathlib import Path
from typing import ClassVar

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class FileWriterInput(BaseModel):
    file_path: str = Field(description="Path to the file to write")
    content: str = Field(description="Content to write to the file")
    create_dirs: bool = Field(default=True, description="Create parent directories if needed")


class FileWriterTool(BaseTool):
    name: str = "file_writer"
    description: str = "Write content to a file. Creates parent directories if needed."
    args_schema: type[BaseModel] = FileWriterInput

    # Class-level constant — not a Pydantic field
    _ENV_KEY: ClassVar[str] = "Q_AGENTS_PROJECT_ROOT"

    def _run(self, file_path: str, content: str, create_dirs: bool = True) -> str:
        project_root = os.environ.get(self._ENV_KEY, "")
        path = Path(file_path)

        # If path is relative and we have a project_root, resolve within it
        if project_root and not path.is_absolute():
            path = Path(project_root) / path

        # Security: reject writes outside project_root when it's set
        if project_root:
            try:
                resolved = path.resolve()
                root_resolved = Path(project_root).resolve()
                if not str(resolved).startswith(str(root_resolved)):
                    return f"Error: path '{file_path}' resolves outside project root '{project_root}'"
            except Exception as e:
                return f"Error resolving path: {e}"

        try:
            if create_dirs:
                path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return f"Successfully wrote {len(content)} chars to {path}"
        except Exception as e:
            return f"Error writing file: {e}"
