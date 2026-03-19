"""Telegram bot tool for client communication."""

import os

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class TelegramBotInput(BaseModel):
    action: str = Field(description="Action: 'send', 'read', 'reply'")
    chat_id: str | None = Field(default=None, description="Telegram chat ID")
    message: str | None = Field(default=None, description="Message text to send")
    reply_to: int | None = Field(default=None, description="Message ID to reply to")


class TelegramBotTool(BaseTool):
    name: str = "telegram_bot"
    description: str = "Interact with clients via Telegram bot. Send messages, read updates, reply to messages."
    args_schema: type[BaseModel] = TelegramBotInput

    def _run(
        self,
        action: str,
        chat_id: str | None = None,
        message: str | None = None,
        reply_to: int | None = None,
    ) -> str:
        bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not bot_token:
            return "Error: TELEGRAM_BOT_TOKEN not configured."

        try:
            import httpx

            base_url = f"https://api.telegram.org/bot{bot_token}"

            if action == "send" and chat_id and message:
                response = httpx.post(
                    f"{base_url}/sendMessage",
                    json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"},
                    timeout=10,
                )
                return f"Message sent: {response.json().get('ok')}"

            elif action == "read":
                response = httpx.get(f"{base_url}/getUpdates", timeout=10)
                updates = response.json().get("result", [])
                if not updates:
                    return "No new messages."
                lines = []
                for u in updates[-10:]:
                    msg = u.get("message", {})
                    lines.append(f"[{msg.get('from', {}).get('first_name')}]: {msg.get('text', '')}")
                return "\n".join(lines)

            return f"Unknown action: {action}"
        except Exception as e:
            return f"Telegram error: {e}"
