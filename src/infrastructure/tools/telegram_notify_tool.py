"""Telegram notification tool for alerts and escalations."""

import os
from typing import ClassVar

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class TelegramNotifyInput(BaseModel):
    level: str = Field(description="Alert level: INFO, WARNING, ERROR, CRITICAL")
    title: str = Field(description="Alert title")
    description: str = Field(description="Alert description")
    agent_id: str | None = Field(default=None, description="Source agent ID")


class TelegramNotifyTool(BaseTool):
    name: str = "telegram_notify"
    description: str = "Send alert notifications to the team Telegram channel."
    args_schema: type[BaseModel] = TelegramNotifyInput

    LEVEL_EMOJI: ClassVar[dict[str, str]] = {
        "INFO": "ℹ️",
        "WARNING": "⚠️",
        "ERROR": "🔴",
        "CRITICAL": "🚨",
    }

    def _run(
        self, level: str, title: str, description: str, agent_id: str | None = None
    ) -> str:
        bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        chat_id = os.getenv("TELEGRAM_ALERT_CHAT_ID")
        if not bot_token or not chat_id:
            return "Error: TELEGRAM_BOT_TOKEN or TELEGRAM_ALERT_CHAT_ID not configured."

        emoji = self.LEVEL_EMOJI.get(level, "📌")
        source = f" ({agent_id})" if agent_id else ""
        message = f"{emoji} *{level}{source}*\n\n*{title}*\n{description}"

        try:
            import httpx

            response = httpx.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"},
                timeout=10,
            )
            return f"Notification sent: {response.json().get('ok')}"
        except Exception as e:
            return f"Notification error: {e}"
