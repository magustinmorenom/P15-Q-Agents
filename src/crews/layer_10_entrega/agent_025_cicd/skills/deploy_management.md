# Skill: Deploy Management

## Descripcion
Gestion completa del proceso de deploy a staging y produccion. Incluye
build de imagenes Docker, push a registry, deploy con zero-downtime, y
verificacion post-deploy con health checks.

## Responsabilidades
- Ejecutar el proceso de deploy paso a paso
- Build y push de Docker images con versionado correcto
- Deploy con estrategia zero-downtime (blue-green o rolling)
- Ejecutar health checks y smoke tests post-deploy
- Crear tags de git para cada release
- Documentar cada deploy para auditoria

## Proceso de Deploy

### Staging Deploy
```
Pre-requisitos:
  [x] Build CI green
  [x] Migraciones aprobadas por DBA (agent_019)
  [x] No hay PRs bloqueados por governance (agent_021)

Pasos:
  1. Build Docker image
     $ docker build -t app:v1.2.0-rc1 .
  2. Run security scan on image
     $ docker scan app:v1.2.0-rc1
  3. Push to registry
     $ docker push registry/app:v1.2.0-rc1
  4. Run migrations on staging DB
     $ alembic upgrade head
  5. Deploy to staging
     $ kubectl set image deployment/app app=registry/app:v1.2.0-rc1
  6. Wait for rollout
     $ kubectl rollout status deployment/app --timeout=300s
  7. Run health checks
     $ curl -f https://staging.app.com/health
  8. Run smoke tests
     $ pytest tests/smoke/ --base-url=https://staging.app.com
  9. Notify success
```

### Production Deploy
```
Pre-requisitos:
  [x] Staging stable >1 hour
  [x] Release Validation GO (agent_026)
  [x] Security clearance (agent_023)
  [x] Backup created

Pasos:
  1. Create backup/snapshot
  2. Tag release in git
     $ git tag v1.2.0
  3. Promote staging image to production tag
     $ docker tag registry/app:v1.2.0-rc1 registry/app:v1.2.0
  4. Deploy with blue-green strategy
  5. Health checks every 30s for 5 min
  6. If all green: switch traffic
  7. If any red: rollback
  8. Post-deploy verification (15 min monitoring)
  9. Notify success
```

## Input
```yaml
deploy_request:
  version: "v1.2.0"
  environment: "staging" | "production"
  strategy: "blue_green" | "rolling"
  pre_checks:
    ci_green: true
    migrations_approved: true
    security_clearance: true
    release_validation_go: true
```

## Output
```json
{
  "deploy_report": {
    "version": "v1.2.0",
    "environment": "production",
    "status": "SUCCESS",
    "strategy": "blue_green",
    "timeline": [
      { "step": "backup", "status": "PASS", "duration_s": 30 },
      { "step": "git_tag", "status": "PASS", "duration_s": 2 },
      { "step": "image_promote", "status": "PASS", "duration_s": 15 },
      { "step": "deploy", "status": "PASS", "duration_s": 120 },
      { "step": "health_checks", "status": "PASS", "duration_s": 300 },
      { "step": "traffic_switch", "status": "PASS", "duration_s": 5 }
    ],
    "total_duration_s": 472,
    "downtime_s": 0,
    "docker_image": "registry/app:v1.2.0@sha256:abc123...",
    "git_tag": "v1.2.0",
    "health_check_results": { "total": 10, "passed": 10 }
  }
}
```

## Reglas
1. NUNCA deploy a produccion sin GO del Release Validation Agent
2. NUNCA deploy sin backup/snapshot previo
3. Health checks deben ejecutarse minimo 5 minutos post-deploy
4. Si health check falla 2 veces consecutivas: rollback automatico
5. Zero downtime es requisito — usar blue-green o rolling
6. Docker images deben tener tag inmutable (sha256 digest)
7. Git tag se crea DESPUES del deploy exitoso (no antes)
8. Logs de deploy se almacenan para auditoria
9. Notificar a todos los stakeholders via message_bus
10. Mantener maximo 5 versiones anteriores para rollback

## Ejemplo de Uso
```
1. Recibir solicitud de deploy via message_bus
2. Verificar pre-requisitos
3. Ejecutar proceso paso a paso
4. En cada paso: verificar exit code y logs
5. Si algun paso falla: detener y reportar
6. Si health checks fallan: ejecutar rollback
7. Si todo OK: notificar exito
8. Archivar reporte en context_manager
```
