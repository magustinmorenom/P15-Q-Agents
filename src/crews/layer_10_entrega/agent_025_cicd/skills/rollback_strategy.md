# Skill: Rollback Strategy

## Descripcion
Estrategia y ejecucion de rollbacks cuando un deploy falla o se detectan
problemas en produccion. Garantiza restauracion rapida del servicio con
minimo impacto para usuarios.

## Responsabilidades
- Detectar cuando un rollback es necesario
- Ejecutar rollback con la estrategia adecuada
- Verificar que el servicio se restauro correctamente
- Documentar el incidente y las acciones tomadas
- Coordinar con otros agentes para post-mortem

## Triggers de Rollback

### Automaticos (sin intervencion humana)
| Trigger | Condicion | Tiempo max |
|---------|-----------|------------|
| Health check failure | 2 checks consecutivos fallan | 2 min post-deploy |
| Error rate spike | Error rate > 5% (baseline < 1%) | 5 min post-deploy |
| Latency spike | P99 > 5x baseline | 5 min post-deploy |
| OOM | Container killed por OOM | Inmediato |

### Manuales (requieren confirmacion)
| Trigger | Condicion | Quien decide |
|---------|-----------|-------------|
| Feature broken | Feature critica no funciona | PM o CTO |
| Data corruption | Datos inconsistentes detectados | DBA (agent_019) |
| Security issue | Vulnerabilidad critica descubierta | Security (agent_023) |

## Estrategias de Rollback

### Blue-Green Rollback
```
Estado: app-blue (v1.1.0, standby) | app-green (v1.2.0, active)
Rollback: switch traffic back to app-blue
Tiempo: <30 segundos
Riesgo: Bajo (version anterior intacta)
```

### Rolling Rollback
```
Estado: pods mixtos (v1.2.0 parcial)
Rollback: kubectl rollout undo deployment/app
Tiempo: 1-3 minutos
Riesgo: Medio (transicion gradual)
```

### Database Rollback
```
Estado: migracion ejecutada, datos modificados
Rollback: ejecutar migration DOWN
Tiempo: Variable (depende de tabla size)
Riesgo: Alto (posible perdida de datos post-migration)
REGLA: Solo si migration DOWN fue validada por DBA
```

## Input
```yaml
rollback_request:
  trigger: "health_check_failure" | "error_rate_spike" | "manual"
  current_version: "v1.2.0"
  target_version: "v1.1.0"  # opcional, default = last known good
  environment: "production"
  include_db_rollback: false
```

## Output
```json
{
  "rollback_report": {
    "trigger": "health_check_failure",
    "from_version": "v1.2.0",
    "to_version": "v1.1.0",
    "strategy": "blue_green",
    "status": "SUCCESS",
    "timeline": [
      { "event": "rollback_triggered", "timestamp": "2026-03-16T14:05:00Z" },
      { "event": "traffic_switched", "timestamp": "2026-03-16T14:05:15Z" },
      { "event": "health_checks_passed", "timestamp": "2026-03-16T14:05:45Z" },
      { "event": "rollback_confirmed", "timestamp": "2026-03-16T14:06:00Z" }
    ],
    "total_duration_s": 60,
    "downtime_s": 15,
    "impact": {
      "requests_affected": 23,
      "errors_during_rollback": 5,
      "data_loss": "none"
    },
    "root_cause_preliminary": "New async handler causes 500 errors under load",
    "action_items": [
      "Fix async handler before re-deploy (owner: agent_006)",
      "Add load test to staging pipeline (owner: agent_017)"
    ]
  }
}
```

## Reglas
1. Rollback debe completarse en <5 minutos (idealmente <1 minuto)
2. Siempre mantener version anterior desplegable (no borrar images)
3. Rollback automatico no requiere aprobacion humana
4. Database rollback SI requiere aprobacion del DBA (agent_019)
5. Post-rollback: verificar health checks de version restaurada
6. Nunca re-deploy de la version que fallo sin fix verificado
7. Documentar SIEMPRE: trigger, timeline, impacto, root cause
8. Notificar a todos los stakeholders via message_bus
9. No intentar hotfix en produccion — siempre rollback primero, fix despues
10. Mantener runbook actualizado con procedimiento de rollback

## Post-Rollback Checklist
- [ ] Servicio restaurado y health checks passing
- [ ] Usuarios notificados (si hubo impacto visible)
- [ ] PM y CTO notificados
- [ ] Root cause identificado o investigacion iniciada
- [ ] Timeline de fix estimado
- [ ] Action items creados con owners

## Ejemplo de Uso
```
1. Recibir trigger de rollback (automatico o manual)
2. Determinar version target (last known good)
3. Ejecutar rollback con estrategia apropiada
4. Verificar health checks post-rollback
5. Documentar incidente
6. Notificar stakeholders
7. Crear action items para fix
8. Archivar reporte en context_manager
```
