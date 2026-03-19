"""Health check tool for system diagnostics."""

from src.infrastructure.agents.base_tool import BaseTool
from pydantic import BaseModel, Field


class HealthCheckInput(BaseModel):
    target: str = Field(description="Target: 'all', 'database', 'redis', 'api', 'agents'")


class HealthCheckTool(BaseTool):
    name: str = "health_check"
    description: str = "Check health of system components: database, Redis, API, agents."
    args_schema: type[BaseModel] = HealthCheckInput

    def _run(self, target: str) -> str:
        results = []

        if target in ("all", "database"):
            results.append(self._check_database())

        if target in ("all", "redis"):
            results.append(self._check_redis())

        if target in ("all", "api"):
            results.append(self._check_api())

        if target in ("all", "agents"):
            results.append(self._check_agents())

        return "\n".join(results) if results else f"Unknown target: {target}"

    @staticmethod
    def _check_database() -> str:
        try:
            from sqlalchemy import create_engine, text
            from src.api.config import get_settings
            settings = get_settings()
            engine = create_engine(settings.database_url.replace("+asyncpg", ""))
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return "✅ Database: healthy"
        except Exception as e:
            return f"❌ Database: {e}"

    @staticmethod
    def _check_redis() -> str:
        try:
            import redis
            from src.api.config import get_settings
            settings = get_settings()
            r = redis.from_url(settings.redis_url)
            r.ping()
            return "✅ Redis: healthy"
        except Exception as e:
            return f"❌ Redis: {e}"

    @staticmethod
    def _check_api() -> str:
        try:
            import httpx
            response = httpx.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                return "✅ API: healthy"
            return f"⚠️ API: status {response.status_code}"
        except Exception as e:
            return f"❌ API: {e}"

    @staticmethod
    def _check_agents() -> str:
        try:
            from sqlalchemy import create_engine, text
            from src.api.config import get_settings
            settings = get_settings()
            engine = create_engine(settings.database_url.replace("+asyncpg", ""))
            with engine.connect() as conn:
                result = conn.execute(text(
                    "SELECT status, COUNT(*) FROM agent_states GROUP BY status"
                ))
                counts = {row[0]: row[1] for row in result}
            summary = ", ".join(f"{k}: {v}" for k, v in counts.items())
            return f"✅ Agents: {summary}"
        except Exception as e:
            return f"❌ Agents: {e}"
