# Skill: Release Checklist

## Descripcion
Definicion y ejecucion del checklist completo de release. Cada item tiene
criterio de evaluacion, clasificacion (critico/no-critico), y metodo de
verificacion (automatico o manual).

## Responsabilidades
- Mantener el checklist de release actualizado
- Ejecutar cada item del checklist verificando contra criterios
- Clasificar resultados como PASS/FAIL/SKIP
- Determinar si items fallidos son bloqueantes
- Generar reporte de ejecucion del checklist

## Release Checklist Completo

### Seccion 1: Build & Tests (CRITICO)
| # | Item | Criterio | Verificacion |
|---|------|----------|-------------|
| 1.1 | CI Build Green | Build exitoso en branch release | Automatico: CI status |
| 1.2 | Unit Tests | 100% passing | Automatico: test report |
| 1.3 | Integration Tests | 100% passing | Automatico: test report |
| 1.4 | E2E Tests | 100% passing | Automatico: test report |
| 1.5 | Test Coverage | >= 80% overall | Automatico: coverage report |
| 1.6 | No Flaky Tests | 0 tests marcados como flaky en run | Automatico: test tags |

### Seccion 2: Security (CRITICO)
| # | Item | Criterio | Verificacion |
|---|------|----------|-------------|
| 2.1 | Vulnerability Scan | 0 CRITICAL, 0 HIGH sin mitigacion | Agent_023 report |
| 2.2 | Dependency CVEs | 0 CRITICAL CVEs | Agent_023 report |
| 2.3 | Secrets Scan | 0 secrets expuestos | Agent_023 report |
| 2.4 | OWASP Compliance | Score >= 80 | Agent_023 report |
| 2.5 | Security Clearance | Agent_023 GO | Agent_023 veredicto |

### Seccion 3: Architecture (CRITICO)
| # | Item | Criterio | Verificacion |
|---|------|----------|-------------|
| 3.1 | ADR Compliance | 0 violaciones | Agent_021 report |
| 3.2 | Boundary Integrity | 0 violaciones CRITICAL | Agent_021 report |
| 3.3 | Contract Compliance | 0 breaking changes | Agent_021 report |
| 3.4 | Governance Score | >= 70 | Agent_021 report |

### Seccion 4: Data (CRITICO)
| # | Item | Criterio | Verificacion |
|---|------|----------|-------------|
| 4.1 | Migrations Approved | Todas aprobadas por DBA | Agent_019 report |
| 4.2 | Migration Reversible | DOWN testeado para cada UP | Agent_019 report |
| 4.3 | Data Integrity | 0 inconsistencias | Agent_019 report |
| 4.4 | Seed Data Updated | Seeds compatibles con nuevo schema | Agent_019 report |

### Seccion 5: Staging (CRITICO)
| # | Item | Criterio | Verificacion |
|---|------|----------|-------------|
| 5.1 | Staging Deploy | Deploy exitoso | Agent_025 report |
| 5.2 | Staging Stability | Estable >= 1 hora | Health check history |
| 5.3 | Smoke Tests | 100% passing en staging | Test report |
| 5.4 | Health Checks | All endpoints healthy | Health check tool |

### Seccion 6: Documentation (NO CRITICO)
| # | Item | Criterio | Verificacion |
|---|------|----------|-------------|
| 6.1 | Changelog | Actualizado para esta version | File check |
| 6.2 | API Docs | Actualizados para nuevos endpoints | File check |
| 6.3 | Release Notes | Redactadas y revisadas | File check |

### Seccion 7: Operational Readiness (NO CRITICO)
| # | Item | Criterio | Verificacion |
|---|------|----------|-------------|
| 7.1 | Rollback Plan | Documentado y testeado | File check |
| 7.2 | Monitoring | Alertas configuradas para nuevas features | Config check |
| 7.3 | Feature Flags | Configurados (si aplica) | Config check |
| 7.4 | Performance | No degradacion vs baseline | Metrics check |

## Input
```yaml
checklist_execution:
  version: "v1.2.0"
  skip_items: ["6.3"]  # items a skippear con justificacion
  skip_reasons:
    "6.3": "Internal release, no public release notes needed"
```

## Output
```json
{
  "checklist_result": {
    "version": "v1.2.0",
    "executed_at": "2026-03-16T10:00:00Z",
    "total_items": 25,
    "passed": 22,
    "failed": 2,
    "skipped": 1,
    "pass_rate": 88,
    "critical_items_status": "ALL_PASS",
    "items": [ { "id": "1.1", "status": "PASS", "detail": "..." } ],
    "blocking": false
  }
}
```

## Reglas
1. Items CRITICOS que fallan son bloqueantes — sin excepcion
2. Items NO CRITICOS que fallan permiten CONDITIONAL GO
3. SKIP requiere justificacion documentada
4. Checklist se ejecuta completo — no se puede ejecutar parcial
5. Cada ejecucion genera reporte inmutable con timestamp
6. Si un agente no responde en 10 minutos, marcar como PENDING
7. PENDING en item CRITICO es equivalente a FAIL
8. Checklist se revisa y actualiza cada 5 releases
9. Nuevos items se agregan como NO CRITICO hasta ser probados
10. Historico de ejecuciones se almacena para auditoria
