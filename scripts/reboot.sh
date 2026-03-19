#!/usr/bin/env bash
set -euo pipefail

# ── Q-Agents — Reboot del entorno ──────────────────────────────────────────
#
# Uso:
#   ./scripts/reboot.sh          → reinicia todo, conserva datos
#   ./scripts/reboot.sh --clean  → reinicia todo desde cero (borra DB)
#

CLEAN=false
if [[ "${1:-}" == "--clean" ]]; then
    CLEAN=true
fi

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

# Colores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

step() { echo -e "\n${GREEN}▶ $1${NC}"; }
warn() { echo -e "${YELLOW}  ⚠ $1${NC}"; }

# ── 1. Matar procesos existentes ──────────────────────────────────────────

step "Deteniendo procesos existentes..."

# Backend (uvicorn)
if pgrep -f "uvicorn src.api.app" > /dev/null 2>&1; then
    pkill -f "uvicorn src.api.app" && echo "  Backend detenido" || true
fi

# Frontend (vite)
if pgrep -f "vite.*apps/web" > /dev/null 2>&1; then
    pkill -f "vite.*apps/web" && echo "  Frontend detenido" || true
fi

sleep 1

# ── 2. Docker (PostgreSQL + Redis) ───────────────────────────────────────

step "Reiniciando infraestructura Docker..."

if $CLEAN; then
    warn "Modo --clean: eliminando volúmenes (se pierden datos)"
    docker compose down -v 2>/dev/null || true
else
    docker compose down 2>/dev/null || true
fi

# Solo levantar infra (Postgres + Redis), no los servicios de app
docker compose up -d postgres redis

# Esperar a que Postgres esté healthy
echo -n "  Esperando Postgres"
for i in $(seq 1 30); do
    if docker compose exec -T postgres pg_isready -U qagents > /dev/null 2>&1; then
        echo -e " ${GREEN}OK${NC}"
        break
    fi
    echo -n "."
    sleep 1
    if [ "$i" -eq 30 ]; then
        echo -e " ${RED}TIMEOUT${NC}"
        echo "Postgres no arrancó en 30s. Revisá 'docker compose logs postgres'"
        exit 1
    fi
done

# ── 3. Dependencias Python ────────────────────────────────────────────────

step "Sincronizando dependencias Python..."
uv sync --quiet

# ── 4. Migraciones ────────────────────────────────────────────────────────

step "Ejecutando migraciones..."
uv run alembic upgrade head

# ── 5. Dependencias Frontend ──────────────────────────────────────────────

step "Sincronizando dependencias Frontend..."
(cd apps/web && npx pnpm install --silent)

# ── 6. Levantar servicios ────────────────────────────────────────────────

step "Levantando Backend (puerto 8000)..."
uv run uvicorn src.api.app:create_app --factory --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo "  PID: $BACKEND_PID"

sleep 2

step "Levantando Frontend (puerto 5173)..."
(cd apps/web && npx pnpm dev) &
FRONTEND_PID=$!
echo "  PID: $FRONTEND_PID"

sleep 2

# ── 7. Resumen ────────────────────────────────────────────────────────────

echo ""
echo -e "${GREEN}══════════════════════════════════════════${NC}"
echo -e "${GREEN}  Q-Agents — Entorno listo${NC}"
echo -e "${GREEN}══════════════════════════════════════════${NC}"
echo ""
echo "  Backend:   http://localhost:8000"
echo "  Frontend:  http://localhost:5173"
echo "  API docs:  http://localhost:8000/docs"
echo "  Postgres:  localhost:5433"
echo "  Redis:     localhost:6379"
echo ""
echo "  Para detener todo: kill $BACKEND_PID $FRONTEND_PID"
echo ""

# Esperar a que terminen (Ctrl+C mata ambos)
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM
wait
