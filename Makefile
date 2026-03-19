.PHONY: dev test lint migrate seed setup docker-up docker-down web

# Development
dev:
	uv run uvicorn src.api.app:create_app --factory --reload --host 0.0.0.0 --port 8000

run:
	uv run python -m src.main

# Testing
test:
	uv run pytest tests/ -v

test-unit:
	uv run pytest tests/unit/ -v

test-integration:
	uv run pytest tests/integration/ -v

test-cov:
	uv run pytest tests/ --cov=src --cov-report=html

# Linting
lint:
	uv run ruff check src/ tests/
	uv run ruff format --check src/ tests/

lint-fix:
	uv run ruff check --fix src/ tests/
	uv run ruff format src/ tests/

# Database
migrate:
	uv run alembic upgrade head

migrate-new:
	uv run alembic revision --autogenerate -m "$(msg)"

seed:
	uv run python scripts/seed_skills.py

# Setup
setup:
	bash scripts/setup.sh

# Docker
docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-build:
	docker compose build

# Reboot
reboot:
	bash scripts/reboot.sh

reboot-clean:
	bash scripts/reboot.sh --clean

# Frontend
web:
	cd apps/web && npx pnpm dev
