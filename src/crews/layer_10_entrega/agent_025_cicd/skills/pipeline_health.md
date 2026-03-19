# Skill: Pipeline Health

## Descripcion
Monitoreo y mantenimiento de la salud del pipeline CI/CD. Rastrea metricas
de builds, tiempos de ejecucion, tasas de exito, y detecta degradacion
del pipeline antes de que impacte al equipo.

## Responsabilidades
- Monitorear metricas de salud del pipeline continuamente
- Detectar degradacion de performance (builds mas lentos)
- Identificar flaky tests y jobs inestables
- Optimizar tiempos de build (caching, paralelismo)
- Generar reportes de salud del pipeline

## Metricas Clave

### Build Metrics
| Metrica | Target | Warning | Critical |
|---------|--------|---------|----------|
| Build Success Rate | >95% | <90% | <80% |
| Avg Build Time | <10min | >15min | >25min |
| P95 Build Time | <15min | >20min | >30min |
| Flaky Test Rate | <2% | >5% | >10% |
| Queue Wait Time | <2min | >5min | >10min |

### Deploy Metrics
| Metrica | Target | Warning | Critical |
|---------|--------|---------|----------|
| Deploy Success Rate | >99% | <95% | <90% |
| Avg Deploy Time | <5min | >10min | >15min |
| Rollback Rate | <5% | >10% | >20% |
| MTTR (Mean Time to Recover) | <15min | >30min | >60min |

### Pipeline Efficiency
| Metrica | Target | Warning | Critical |
|---------|--------|---------|----------|
| Cache Hit Rate | >80% | <60% | <40% |
| Parallelism Utilization | >70% | <50% | <30% |
| Resource Utilization | 60-80% | >90% or <30% | >95% |

## Input
```yaml
pipeline_health_request:
  period: "last_24h" | "last_7d" | "last_sprint"
  pipelines: ["main-ci", "staging-deploy", "production-deploy"]
  include_recommendations: true
```

## Output
```json
{
  "pipeline_health": {
    "timestamp": "2026-03-16T10:00:00Z",
    "period": "last_7d",
    "overall_status": "YELLOW",
    "pipelines": {
      "main-ci": {
        "status": "YELLOW",
        "builds_total": 85,
        "builds_success": 78,
        "success_rate": 91.8,
        "avg_duration_min": 12.3,
        "p95_duration_min": 18.5,
        "flaky_tests": 3,
        "trend": "build time increasing +15% vs last week"
      },
      "staging-deploy": {
        "status": "GREEN",
        "deploys_total": 12,
        "deploys_success": 12,
        "success_rate": 100,
        "avg_duration_min": 4.2
      },
      "production-deploy": {
        "status": "GREEN",
        "deploys_total": 2,
        "deploys_success": 2,
        "rollbacks": 0,
        "avg_duration_min": 6.8
      }
    },
    "flaky_tests": [
      { "test": "test_async_handler", "fail_rate": 12, "last_failure": "2026-03-15" }
    ],
    "recommendations": [
      "Investigate build time increase in main-ci (12.3min avg, target <10min)",
      "Fix or quarantine 3 flaky tests (test_async_handler worst at 12% fail rate)",
      "Consider adding Docker layer caching (cache hit rate only 65%)"
    ]
  }
}
```

## Reglas
1. Pipeline health se monitorea continuamente (no solo cuando falla)
2. Build time increase >20% vs baseline es WARNING automatico
3. Flaky tests >5% deben ser quarantined hasta que se fixen
4. Cache optimization review cada 2 semanas
5. Success rate <80% en cualquier pipeline es CRITICAL
6. MTTR >60 minutos requiere review del proceso de rollback
7. Resource utilization >90% sostenido requiere scaling
8. Metricas se publican en dashboard via message_bus
9. Reportes semanales automaticos al equipo
10. Comparar con pipeline health de industria (benchmarks)

## Optimizaciones Comunes
- **Docker layer caching**: Ordenar Dockerfile para maximizar cache hits
- **Test parallelism**: Ejecutar tests en paralelo cuando no tienen dependencias
- **Dependency caching**: Cachear node_modules, pip packages entre builds
- **Incremental builds**: Solo rebuildar lo que cambio
- **Test splitting**: Distribuir tests en multiples runners

## Ejemplo de Uso
```
1. Obtener logs y metricas de pipelines via context_manager
2. Calcular metricas clave por pipeline
3. Comparar con targets y periodos anteriores
4. Identificar degradaciones y anomalias
5. Detectar flaky tests
6. Formular recomendaciones
7. Publicar reporte via message_bus
8. Archivar en context_manager
```
