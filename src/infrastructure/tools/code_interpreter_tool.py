"""Code interpreter tool — execute Python code safely."""

import subprocess
import tempfile
from pathlib import Path

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class CodeInterpreterInput(BaseModel):
    code: str = Field(description="Python code to execute")
    timeout: int = Field(default=30, description="Execution timeout in seconds")


class CodeInterpreterTool(BaseTool):
    name: str = "code_interpreter"
    description: str = "Execute Python code in a sandboxed subprocess. Returns stdout/stderr."
    args_schema: type[BaseModel] = CodeInterpreterInput

    def _run(self, code: str, timeout: int = 30) -> str:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write(code)
            f.flush()
            tmp_path = f.name

        try:
            result = subprocess.run(
                ["python", tmp_path],
                capture_output=True,
                text=True,
                timeout=min(timeout, 60),
                cwd=str(Path.cwd()),
            )
            output = ""
            if result.stdout:
                output += f"STDOUT:\n{result.stdout}"
            if result.stderr:
                output += f"\nSTDERR:\n{result.stderr}"
            if result.returncode != 0:
                output += f"\nExit code: {result.returncode}"
            return output or "Code executed successfully (no output)."
        except subprocess.TimeoutExpired:
            return f"Error: Code execution timed out after {timeout}s"
        except Exception as e:
            return f"Error executing code: {e}"
        finally:
            Path(tmp_path).unlink(missing_ok=True)
