"""Git operations tool for agents."""

import subprocess
from typing import ClassVar

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class GitInput(BaseModel):
    command: str = Field(description="Git command to execute (e.g., 'status', 'log --oneline -10', 'diff')")


class GitTool(BaseTool):
    name: str = "git"
    description: str = "Execute git commands. Supports: status, log, diff, branch, add, commit, checkout, merge."
    args_schema: type[BaseModel] = GitInput

    # Commands that are safe to run
    ALLOWED_PREFIXES: ClassVar[list[str]] = [
        "status", "log", "diff", "branch", "show", "ls-files",
        "add", "commit", "checkout", "merge", "stash", "tag",
        "remote", "fetch", "pull",
    ]

    # Destructive commands that are blocked
    BLOCKED: ClassVar[list[str]] = ["push --force", "reset --hard", "clean -f", "branch -D"]

    def _run(self, command: str) -> str:
        # Safety checks
        for blocked in self.BLOCKED:
            if blocked in command:
                return f"Error: '{blocked}' is blocked for safety. Use dashboard for destructive operations."

        cmd_prefix = command.split()[0] if command.strip() else ""
        if cmd_prefix not in self.ALLOWED_PREFIXES:
            return f"Error: git {cmd_prefix} is not in the allowed commands list."

        try:
            result = subprocess.run(
                ["git"] + command.split(),
                capture_output=True,
                text=True,
                timeout=30,
            )
            output = result.stdout
            if result.stderr:
                output += f"\n{result.stderr}"
            return output or "Command completed (no output)."
        except subprocess.TimeoutExpired:
            return "Error: Git command timed out"
        except Exception as e:
            return f"Error: {e}"
