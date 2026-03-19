"""Docker tool for container management."""

import subprocess
from typing import ClassVar

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class DockerInput(BaseModel):
    action: str = Field(description="Action: 'ps', 'logs', 'build', 'up', 'down', 'exec'")
    service: str | None = Field(default=None, description="Docker service name")
    command: str | None = Field(default=None, description="Command for exec action")


class DockerTool(BaseTool):
    name: str = "docker"
    description: str = "Manage Docker containers: list, view logs, build, start/stop services."
    args_schema: type[BaseModel] = DockerInput

    ALLOWED_ACTIONS: ClassVar[set[str]] = {"ps", "logs", "build", "up", "down", "exec", "images"}

    def _run(
        self, action: str, service: str | None = None, command: str | None = None
    ) -> str:
        if action not in self.ALLOWED_ACTIONS:
            return f"Error: Action '{action}' not allowed. Use: {', '.join(self.ALLOWED_ACTIONS)}"

        try:
            if action == "ps":
                cmd = ["docker", "compose", "ps"]
            elif action == "logs" and service:
                cmd = ["docker", "compose", "logs", "--tail=50", service]
            elif action == "build":
                cmd = ["docker", "compose", "build"] + ([service] if service else [])
            elif action == "up":
                cmd = ["docker", "compose", "up", "-d"] + ([service] if service else [])
            elif action == "down":
                cmd = ["docker", "compose", "down"]
            elif action == "exec" and service and command:
                cmd = ["docker", "compose", "exec", service] + command.split()
            else:
                return f"Missing required parameters for action '{action}'."

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            output = result.stdout
            if result.stderr:
                output += f"\n{result.stderr}"
            return output or "Command completed."
        except subprocess.TimeoutExpired:
            return "Docker command timed out."
        except Exception as e:
            return f"Docker error: {e}"
