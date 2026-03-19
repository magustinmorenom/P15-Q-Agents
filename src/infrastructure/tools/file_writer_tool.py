"""File writing tool for agents."""

from pathlib import Path

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class FileWriterInput(BaseModel):
    file_path: str = Field(description="Path to the file to write")
    content: str = Field(description="Content to write to the file")
    create_dirs: bool = Field(default=True, description="Create parent directories if needed")


class FileWriterTool(BaseTool):
    name: str = "file_writer"
    description: str = "Write content to a file. Creates parent directories if needed."
    args_schema: type[BaseModel] = FileWriterInput

    def _run(self, file_path: str, content: str, create_dirs: bool = True) -> str:
        path = Path(file_path)
        try:
            if create_dirs:
                path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return f"Successfully wrote {len(content)} chars to {file_path}"
        except Exception as e:
            return f"Error writing file: {e}"
