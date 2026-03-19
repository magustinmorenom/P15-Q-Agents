"""FastAPI application factory for Mission Control API."""

import os
from contextlib import asynccontextmanager

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI

# Load .env BEFORE any CrewAI/litellm imports
_env_path = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_env_path)

from src.api.config import get_settings
from src.api.middleware.cors import setup_cors
from src.api.routers import agents, health, messages, pipeline, tasks, ws


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    settings = get_settings()
    print(f"Q-Agents API starting on {settings.api_host}:{settings.api_port}")

    # Connect to message bus
    from src.infrastructure.message_bus.bus import get_message_bus

    try:
        bus = await get_message_bus(settings.redis_url)
        print("Connected to Redis message bus")
    except Exception as e:
        print(f"Warning: Could not connect to Redis: {e}")

    # Reset all agent states to IDLE on startup (clean slate after restart)
    try:
        from sqlalchemy import update
        from src.infrastructure.database.connection import get_session_factory
        from src.infrastructure.database.models import AgentState
        factory = get_session_factory()
        async with factory() as db:
            await db.execute(
                update(AgentState).values(status="IDLE", current_task=None)
            )
            await db.commit()
        print("Agent states reset to IDLE")
    except Exception as e:
        print(f"Warning: Could not reset agent states: {e}")

    yield

    # Shutdown
    print("Q-Agents API shutting down")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="Q-Agents Mission Control API",
        description="API for the Q-Agents Software Factory — 27 autonomous agents",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Middleware
    setup_cors(app, settings.cors_origins)

    # Routers
    app.include_router(health.router, tags=["Health"])
    app.include_router(agents.router, prefix="/agents", tags=["Agents"])
    app.include_router(messages.router, prefix="/messages", tags=["Messages"])
    app.include_router(pipeline.router, prefix="/pipeline", tags=["Pipeline"])
    app.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
    app.include_router(ws.router, tags=["WebSocket"])

    return app
