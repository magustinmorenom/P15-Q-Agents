# Skill: Evolution Report

## Descripcion
Reporte de evolucion del proyecto que muestra la trayectoria historica
de drift, scope, decisiones y salud general. Permite identificar tendencias,
patrones recurrentes y predecir problemas futuros.

## Responsabilidades
- Compilar datos historicos de drift de multiples sprints
- Calcular tendencias y proyecciones
- Identificar patrones recurrentes (ej: scope creep siempre en semana 2)
- Generar visualizaciones de evolucion
- Producir insights accionables basados en datos historicos

## Input
```yaml
evolution_report_request:
  period: "last_3_sprints" | "last_6_sprints" | "project_lifetime"
  dimensions: ["scope", "timeline", "architecture", "stack", "team"]
  include_projections: true
```

## Output
```json
{
  "evolution_report": {
    "period": "S03 - S05 (2026-02-01 to 2026-03-16)",
    "sprints_analyzed": 3,
    "overall_trajectory": "stable_with_concerns",
    "dimension_trends": {
      "scope": {
        "values": [85, 78, 72],
        "trend": "declining",
        "rate": "-4.3 points/sprint",
        "projection_S08": 59,
        "concern": "Will reach RED threshold in 3 sprints at current rate"
      },
      "timeline": {
        "values": [90, 82, 70],
        "trend": "declining",
        "rate": "-10 points/sprint",
        "projection_S08": 40,
        "concern": "CRITICAL: Accelerating delay, will miss release date"
      },
      "architecture": {
        "values": [88, 90, 92],
        "trend": "improving",
        "rate": "+2 points/sprint",
        "projection_S08": 98,
        "concern": null
      },
      "stack": {
        "values": [80, 75, 75],
        "trend": "stable",
        "rate": "-1.7 points/sprint",
        "projection_S08": 70,
        "concern": "CVE backlog growing slowly"
      },
      "team": {
        "values": [82, 85, 87],
        "trend": "improving",
        "rate": "+2.5 points/sprint",
        "projection_S08": 95,
        "concern": null
      }
    },
    "patterns_detected": [
      "Scope creep peaks in day 3-5 of each sprint (post-planning additions)",
      "Timeline drift accelerates after scope creep events",
      "Architecture health improves consistently (governance agent effective)"
    ],
    "key_insights": [
      "Root cause of timeline drift is scope creep, not engineering velocity",
      "Team/agent performance is improving sprint over sprint",
      "Architecture decisions are being respected increasingly well"
    ],
    "recommendations": [
      "Address scope creep root cause (stakeholder change requests) urgently",
      "Consider re-planning release date based on realistic velocity",
      "Continue current architecture governance practices (working well)"
    ]
  }
}
```

## Visualizaciones
Generar graficos ASCII para inclusion en reportes:
```
Scope Drift Trend (S03-S05):
100 |
 90 | *
 80 |   *
 70 |     *
 60 |       * (projected S06)
 50 |         * (projected S07)
    +---+---+---+---+---+---
     S03 S04 S05 S06 S07 S08
     --- actual ---  projected
```

## Reglas
1. Minimo 3 sprints de datos para calcular tendencia (menos es insuficiente)
2. Proyecciones usan regresion lineal simple sobre ultimos N sprints
3. Patrones requieren al menos 2 ocurrencias para ser reportados
4. Insights deben ser causales, no solo correlacionales (buscar root cause)
5. Recomendaciones priorizadas: primero lo que empeora mas rapido
6. No extrapolar mas de 3 sprints hacia el futuro (incertidumbre muy alta)
7. Si tendencia cambia de direccion, reportar inflexion explicita
8. Comparar con baseline del proyecto (sprint 1-2) para perspectiva
9. Reporte se genera automaticamente al cierre de cada sprint
10. Datos historicos se almacenan en context_manager inmutables

## Ejemplo de Uso
```
1. Obtener reportes historicos de drift via context_manager
2. Compilar series temporales por dimension
3. Calcular tendencias con regresion lineal
4. Generar proyecciones
5. Detectar patrones recurrentes
6. Formular insights causales
7. Generar recomendaciones priorizadas
8. Publicar reporte via message_bus a PM y CTO
9. Archivar en context_manager
```
