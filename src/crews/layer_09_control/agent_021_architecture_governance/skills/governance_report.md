# Skill: Governance Report

## Descripcion
Generacion de reportes consolidados de governance arquitectonica. Combina
resultados de ADR compliance, boundary enforcement, contract compliance y
dependency audit en un reporte ejecutivo para stakeholders.

## Responsabilidades
- Consolidar resultados de todas las auditorias de governance
- Calcular metricas de salud arquitectonica
- Generar trending historico (mejorando o empeorando)
- Producir reporte ejecutivo para Tech Lead y PM
- Recomendar acciones prioritarias

## Input
```yaml
governance_report_request:
  period: "sprint" | "release" | "custom"
  sprint_id: "S05"
  include:
    - adr_compliance
    - boundary_enforcement
    - contract_compliance
    - dependency_audit
```

## Output
```json
{
  "governance_report": {
    "report_id": "GOV-2026-S05",
    "period": "Sprint S05 (2026-03-01 to 2026-03-15)",
    "overall_health": "YELLOW",
    "score": 82,
    "sections": {
      "adr_compliance": {
        "score": 95,
        "status": "GREEN",
        "adrs_checked": 12,
        "violations": 1,
        "trend": "stable"
      },
      "boundaries": {
        "score": 78,
        "status": "YELLOW",
        "modules_checked": 27,
        "violations": 3,
        "trend": "declining"
      },
      "contracts": {
        "score": 90,
        "status": "GREEN",
        "contracts_checked": 15,
        "violations": 1,
        "trend": "improving"
      },
      "dependencies": {
        "score": 65,
        "status": "RED",
        "total_deps": 45,
        "issues": 5,
        "trend": "declining"
      }
    },
    "top_issues": [
      "3 boundary violations in layer_10_entrega (trend: new this sprint)",
      "2 dependencies with known CVEs (requests, pillow)",
      "1 breaking change in orders API contract"
    ],
    "recommendations": [
      "Priorizar fix de CVEs en dependencies (security risk)",
      "Review boundary violations before next release",
      "Update ADR-003 to include Redis as approved cache layer"
    ]
  }
}
```

## Scoring System
| Score | Status | Significado |
|-------|--------|-------------|
| 90-100 | GREEN | Arquitectura saludable, cumplimiento alto |
| 70-89 | YELLOW | Problemas menores, atencion requerida |
| 50-69 | ORANGE | Problemas significativos, accion urgente |
| 0-49 | RED | Arquitectura en riesgo, bloqueo recomendado |

Calculo del score por seccion:
- Base: 100 puntos
- Cada violacion CRITICAL: -15 puntos
- Cada violacion HIGH: -10 puntos
- Cada violacion MEDIUM: -5 puntos
- Cada violacion LOW: -2 puntos
- Bonus: +5 si mejoro vs sprint anterior

## Reglas
1. Reporte se genera automaticamente al cierre de cada sprint
2. Score overall es promedio ponderado de secciones (security pesa doble)
3. Trend se calcula comparando con ultimos 3 sprints
4. Si score overall < 50, recomendar bloqueo de nuevas features hasta remediar
5. Top issues limitado a 5 items mas criticos
6. Recomendaciones deben ser accionables (que hacer, quien, cuando)
7. Reporte se publica via message_bus al PM y al Architect Agent
8. Historico de reportes se almacena en context_manager
9. Graficos de tendencia en formato ASCII para compatibilidad
10. Cada reporte incluye link a los reportes detallados de cada seccion

## Ejemplo de Uso
```
1. Recolectar resultados de auditorias del sprint via context_manager
2. Calcular scores por seccion
3. Calcular score overall ponderado
4. Comparar con sprints anteriores para trends
5. Identificar top issues
6. Generar recomendaciones accionables
7. Compilar reporte
8. Publicar via message_bus
9. Almacenar en context_manager
```
