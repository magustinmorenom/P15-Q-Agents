"""Playwright tool for E2E testing and browser automation."""

import subprocess

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class PlaywrightInput(BaseModel):
    action: str = Field(description="Action: 'run_test', 'screenshot', 'navigate'")
    url: str | None = Field(default=None, description="URL to navigate to")
    test_file: str | None = Field(default=None, description="Test file to run")
    selector: str | None = Field(default=None, description="CSS selector for interactions")


class PlaywrightTool(BaseTool):
    name: str = "playwright"
    description: str = "Run Playwright E2E tests or browser automation. Navigate, screenshot, and test web pages."
    args_schema: type[BaseModel] = PlaywrightInput

    def _run(
        self,
        action: str,
        url: str | None = None,
        test_file: str | None = None,
        selector: str | None = None,
    ) -> str:
        if action == "run_test" and test_file:
            try:
                result = subprocess.run(
                    ["npx", "playwright", "test", test_file],
                    capture_output=True, text=True, timeout=120,
                )
                return result.stdout + result.stderr
            except Exception as e:
                return f"Playwright error: {e}"

        elif action == "screenshot" and url:
            return f"[Stub] Would capture screenshot of {url}"

        elif action == "navigate" and url:
            return f"[Stub] Would navigate to {url} and return page content"

        return f"Unknown action: {action}. Provide required parameters."
