"""File reading tool for agents."""

from pathlib import Path

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class FileReadInput(BaseModel):
    file_path: str = Field(description="Path to the file to read")
    encoding: str = Field(default="utf-8", description="File encoding")


class FileReadTool(BaseTool):
    name: str = "file_read"
    description: str = "Read the contents of a file. Returns the full text content."
    args_schema: type[BaseModel] = FileReadInput

    def _run(self, file_path: str, encoding: str = "utf-8") -> str:
        path = Path(file_path)
        if not path.exists():
            return f"Error: File not found: {file_path}"
        if not path.is_file():
            return f"Error: Not a file: {file_path}"
        try:
            return path.read_text(encoding=encoding)
        except Exception as e:
            return f"Error reading file: {e}"
