# Skill: Validation Consolidation

## Descripcion
Consolidacion de validaciones de multiples agentes de control en una
vista unificada. Recolecta, normaliza y presenta el estado de cada
validacion necesaria para el release.

## Responsabilidades
- Consultar cada agente de control por su veredicto
- Normalizar formatos de reporte de distintos agentes
- Detectar validaciones faltantes o expiradas
- Calcular readiness general del release
- Generar vista consolidada para toma de decision

## Agentes de Control a Consultar

### Validadores Primarios (bloquean release)
| Agente | Que valida | Reporte esperado |
|--------|-----------|-----------------|
| Agent_017 | Tests passing, coverage | Test execution report |
| Agent_019 | Migrations, data integrity | DBA approval report |
| Agent_021 | Architecture compliance | Governance report |
| Agent_023 | Security posture | Security report |
| Agent_025 | CI/CD pipeline, staging | Deploy report |

### Validadores Secundarios (informan pero no bloquean)
| Agente | Que valida | Reporte esperado |
|--------|-----------|-----------------|
| Agent_014 | UI consistency | Design review report |
| Agent_020 | Tech debt status | Debt register |
| Agent_022 | Plan vs reality drift | Drift report |
| Agent_024 | Agent improvement status | Learning report |

## Input
```yaml
consolidation_request:
  version: "v1.2.0"
  agents_to_consult:
    primary: [17, 19, 21, 23, 25]
    secondary: [14, 20, 22, 24]
  timeout_minutes: 10
  include_expired: false  # reportes mas viejos de 24h
```

## Output
```json
{
  "validation_matrix": {
    "version": "v1.2.0",
    "timestamp": "2026-03-16T10:00:00Z",
    "readiness": 85,
    "primary_validators": {
      "agent_017_tests": {
        "status": "APPROVED",
        "report_id": "TEST-2026-0042",
        "report_age_hours": 2,
        "summary": "All 342 tests passing, coverage 87%",
        "conditions": []
      },
      "agent_019_dba": {
        "status": "APPROVED",
        "report_id": "DBA-2026-0042",
        "report_age_hours": 4,
        "summary": "3 migrations approved, schema consistent",
        "conditions": ["Migration 003 should run during low-traffic window"]
      },
      "agent_023_security": {
        "status": "CONDITIONAL",
        "report_id": "SEC-2026-0042",
        "report_age_hours": 1,
        "summary": "Score 75, 0 critical, 2 high with mitigation",
        "conditions": ["Fix HIGH vulns within 7 days post-release"]
      }
    },
    "secondary_validators": {
      "agent_022_drift": {
        "status": "INFO",
        "report_id": "DRIFT-2026-0042",
        "summary": "Scope drift at 15%, within acceptable range"
      }
    },
    "missing_validations": [],
    "expired_validations": [],
    "overall": {
      "primary_all_approved": false,
      "primary_blocking": 0,
      "primary_conditional": 1,
      "recommendation": "CONDITIONAL_GO"
    }
  }
}
```

## Reglas
1. Todos los validadores primarios DEBEN responder (PENDING = bloqueante)
2. Reportes con mas de 24 horas se consideran expirados y requieren refresh
3. Status normalizados: APPROVED, CONDITIONAL, BLOCKED, PENDING, NOT_APPLICABLE
4. CONDITIONAL requiere lista explicita de condiciones
5. Un solo BLOCKED en primarios = recommendation NO_GO
6. Readiness score = (approved_primary / total_primary) * 100
7. Si readiness < 60%: NO_GO recomendado
8. Si readiness 60-99%: CONDITIONAL_GO recomendado
9. Si readiness = 100%: GO recomendado
10. Consolidacion se ejecuta en un solo punto en el tiempo (snapshot)

## Timeouts y Retries
- Timeout per agent: 10 minutos
- Retries: 2 intentos antes de marcar PENDING
- Si >2 agentes PENDING: no generar recomendacion, esperar

## Ejemplo de Uso
```
1. Consultar agent_registry para estado de agentes
2. Para cada agente primario: obtener ultimo reporte via context_manager
3. Para cada agente secundario: obtener ultimo reporte
4. Verificar frescura de reportes (<24h)
5. Normalizar status a formato comun
6. Calcular readiness score
7. Generar recomendacion
8. Compilar matriz de validacion
9. Publicar via message_bus
```
