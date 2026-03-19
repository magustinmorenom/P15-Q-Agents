# Skill: Docker Setup

## Descripcion
Configuracion completa del entorno Docker del proyecto: Dockerfiles
optimizados para desarrollo y produccion, docker-compose para entorno
local, y configuracion de servicios auxiliares (base de datos, cache,
etc.).

## Responsabilidades
- Crear Dockerfiles optimizados (multi-stage builds)
- Configurar docker-compose para desarrollo local
- Configurar servicios auxiliares (DB, cache, queue)
- Optimizar imagenes para tamano y seguridad
- Documentar comandos de uso

## Dockerfile de Produccion (Multi-stage)
```dockerfile
# Stage 1: Dependencies
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --only=production

# Stage 2: Build
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 3: Production
FROM node:20-alpine AS production
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup -g 1001 -S appgroup && \
    adduser -S appuser -u 1001
COPY --from=deps /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
COPY --from=build /app/package.json ./
USER appuser
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD wget -q --spider http://localhost:3000/health || exit 1
CMD ["node", "dist/main.js"]
```

## Docker Compose para Desarrollo
```yaml
version: '3.8'

services:
  app:
    build:
      context: .
      dockerfile: docker/Dockerfile.dev
    ports:
      - "3000:3000"
    volumes:
      - .:/app
      - /app/node_modules
    environment:
      - NODE_ENV=development
      - DATABASE_URL=postgresql://dev:dev@postgres:5432/devdb
      - REDIS_URL=redis://redis:6379
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy

  postgres:
    image: postgres:16-alpine
    ports:
      - "5432:5432"
    environment:
      POSTGRES_DB: devdb
      POSTGRES_USER: dev
      POSTGRES_PASSWORD: dev
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U dev"]
      interval: 5s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 5s
      retries: 5

volumes:
  postgres_data:
```

## Reglas de Optimizacion
1. Multi-stage builds SIEMPRE (reducir tamano de imagen)
2. Usar alpine como imagen base (seguridad + tamano)
3. Non-root user en produccion (seguridad)
4. HEALTHCHECK en cada servicio (observabilidad)
5. .dockerignore completo (no copiar node_modules, .git, tests)
6. Layer caching: COPY package*.json antes de COPY . (optimizar rebuild)
7. Volumes para desarrollo (hot-reload sin rebuild)
8. Named volumes para datos persistentes (DB)

## .dockerignore
```
node_modules
.git
.github
tests
coverage
docs
*.md
.env
.env.*
!.env.example
dist
```

## Comandos Estandar
```bash
# Desarrollo
docker-compose -f docker-compose.dev.yml up -d
docker-compose -f docker-compose.dev.yml logs -f app
docker-compose -f docker-compose.dev.yml down

# Produccion (build)
docker build -t app:latest -f docker/Dockerfile .
docker run -p 3000:3000 --env-file .env app:latest

# Utilities
docker-compose exec app npm run migrate
docker-compose exec app npm run seed
docker-compose exec postgres psql -U dev -d devdb
```

## Verificacion
1. `docker build` completa sin errores
2. `docker-compose up` levanta todos los servicios
3. Healthchecks pasan para todos los servicios
4. Hot-reload funciona en desarrollo (cambiar archivo → reload automatico)
5. Imagen de produccion < 200MB (Node.js) o < 100MB (Go/Rust)
6. No hay secrets hardcodeados en Dockerfile ni docker-compose
