# Skill: CI/CD Setup

## Descripcion
Configuracion completa de pipelines de Continuous Integration y
Continuous Deployment usando GitHub Actions. Los pipelines garantizan
que cada cambio pase validaciones automaticas antes de llegar a
produccion.

## Responsabilidades
- Crear workflows de CI para validacion en PRs
- Crear workflows de CD para deployment automatico
- Configurar quality gates con umbrales minimos
- Configurar caching para optimizar tiempos
- Documentar secrets necesarios

## CI Pipeline (ci.yml)
```yaml
name: CI Pipeline
on:
  pull_request:
    branches: [main, develop]
  push:
    branches: [develop]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4  # o setup-python
        with:
          cache: 'npm'  # o pip
      - run: npm ci
      - run: npm run lint
      - run: npm run type-check  # si TypeScript

  test:
    runs-on: ubuntu-latest
    needs: lint
    services:
      postgres:  # si se necesita DB
        image: postgres:16
        env:
          POSTGRES_DB: test
          POSTGRES_PASSWORD: test
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm run test:unit -- --coverage
      - run: npm run test:integration
      - uses: actions/upload-artifact@v4
        with:
          name: coverage
          path: coverage/

  build:
    runs-on: ubuntu-latest
    needs: test
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm run build
      - uses: actions/upload-artifact@v4
        with:
          name: build
          path: dist/

  quality-gate:
    runs-on: ubuntu-latest
    needs: [lint, test, build]
    steps:
      - name: Check coverage threshold
        run: |
          COVERAGE=$(cat coverage/coverage-summary.json | jq '.total.lines.pct')
          if (( $(echo "$COVERAGE < 80" | bc -l) )); then
            echo "Coverage $COVERAGE% < 80% minimum"
            exit 1
          fi
```

## CD Pipeline (cd.yml)
```yaml
name: CD Pipeline
on:
  push:
    branches: [main]

jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build Docker image
        run: docker build -t app:${{ github.sha }} .
      - name: Push to registry
        run: docker push registry/app:${{ github.sha }}
      - name: Deploy to staging
        run: ./scripts/deploy.sh staging ${{ github.sha }}
      - name: Smoke tests
        run: npm run test:smoke -- --env=staging

  deploy-production:
    runs-on: ubuntu-latest
    needs: deploy-staging
    environment: production  # manual approval gate
    steps:
      - name: Deploy to production
        run: ./scripts/deploy.sh production ${{ github.sha }}
```

## Quality Gates
| Gate               | Umbral   | Accion si falla        |
|--------------------|----------|------------------------|
| Lint errors        | 0        | Bloquear PR            |
| Type errors        | 0        | Bloquear PR            |
| Unit test failures | 0        | Bloquear PR            |
| Line coverage      | >= 80%   | Bloquear PR            |
| Build              | Success  | Bloquear PR            |
| Security scan      | 0 crit   | Bloquear PR + alerta   |
| Bundle size        | < 500KB  | Warning (no bloquear)  |

## Reglas
1. CI se ejecuta en CADA PR — sin excepciones
2. CD a staging es automatico en merge a main
3. CD a produccion requiere aprobacion manual
4. Cache de dependencias siempre habilitado (ahorra 60-80% de tiempo)
5. Secrets NUNCA se hardcodean — usar GitHub Secrets
6. Workflows se versionan en el repo (Infrastructure as Code)
7. Si CI falla, la PR no se puede mergear

## Secrets Requeridos
```
DATABASE_URL          - Connection string de la DB
REDIS_URL             - Connection string de Redis
DOCKER_REGISTRY       - URL del registry de Docker
DOCKER_USERNAME       - Username del registry
DOCKER_PASSWORD       - Password del registry
DEPLOY_SSH_KEY        - SSH key para deploy
STAGING_HOST          - Host del servidor de staging
PRODUCTION_HOST       - Host del servidor de produccion
```
