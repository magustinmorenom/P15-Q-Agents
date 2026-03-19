"""Email sending tool for agents."""

import os
import smtplib
from email.mime.text import MIMEText

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class EmailSendInput(BaseModel):
    to: str = Field(description="Recipient email address")
    subject: str = Field(description="Email subject")
    body: str = Field(description="Email body (plain text or HTML)")
    html: bool = Field(default=False, description="Whether body is HTML")


class EmailSendTool(BaseTool):
    name: str = "email_send"
    description: str = "Send an email notification. Used for escalations and reports."
    args_schema: type[BaseModel] = EmailSendInput

    def _run(self, to: str, subject: str, body: str, html: bool = False) -> str:
        smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER")
        smtp_pass = os.getenv("SMTP_PASSWORD")

        if not smtp_user or not smtp_pass:
            return "Error: SMTP credentials not configured (SMTP_USER, SMTP_PASSWORD)."

        msg = MIMEText(body, "html" if html else "plain")
        msg["Subject"] = f"[Q-Agents] {subject}"
        msg["From"] = smtp_user
        msg["To"] = to

        try:
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
            return f"Email sent to {to}: {subject}"
        except Exception as e:
            return f"Email error: {e}"
