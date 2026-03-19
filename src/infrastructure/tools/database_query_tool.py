"""Database query tool for agents (read-only)."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class DatabaseQueryInput(BaseModel):
    query: str = Field(description="SQL SELECT query to execute (read-only)")
    params: dict = Field(default_factory=dict, description="Query parameters")


class DatabaseQueryTool(BaseTool):
    name: str = "database_query"
    description: str = "Execute a read-only SQL query against the project database. Only SELECT statements allowed."
    args_schema: type[BaseModel] = DatabaseQueryInput

    def _run(self, query: str, params: dict | None = None) -> str:
        # Safety check: only allow SELECT
        normalized = query.strip().upper()
        if not normalized.startswith("SELECT"):
            return "Error: Only SELECT queries are allowed for safety."

        # This is a sync wrapper — in production, use async session
        try:
            from sqlalchemy import create_engine, text

            from src.api.config import get_settings

            settings = get_settings()
            sync_url = settings.database_url.replace("+asyncpg", "")
            engine = create_engine(sync_url)
            with engine.connect() as conn:
                result = conn.execute(text(query), params or {})
                rows = result.fetchall()
                columns = result.keys()
                if not rows:
                    return "Query returned no results."
                header = " | ".join(columns)
                lines = [header, "-" * len(header)]
                for row in rows[:50]:  # Limit results
                    lines.append(" | ".join(str(v) for v in row))
                return "\n".join(lines)
        except Exception as e:
            return f"Error executing query: {e}"
