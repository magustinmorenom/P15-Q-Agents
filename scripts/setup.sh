#!/usr/bin/env bash
set -euo pipefail

echo "=== Q-Agents Setup ==="

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "Docker required but not installed."; exit 1; }
command -v uv >/dev/null 2>&1 || { echo "uv required but not installed. Install: curl -LsSf https://astral.sh/uv/install.sh | sh"; exit 1; }

# Copy env file if not exists
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env from .env.example — please update ANTHROPIC_API_KEY"
fi

# Start infrastructure
echo "Starting PostgreSQL + Redis..."
docker compose up -d postgres redis

# Wait for services
echo "Waiting for services to be healthy..."
sleep 5

# Install Python deps
echo "Installing Python dependencies..."
uv sync

# Run migrations
echo "Running database migrations..."
uv run alembic upgrade head 2>/dev/null || echo "Alembic not configured yet, using init.sql"

echo ""
echo "=== Setup Complete ==="
echo "  API:  make dev"
echo "  Flow: make run"
echo "  Web:  make web"
