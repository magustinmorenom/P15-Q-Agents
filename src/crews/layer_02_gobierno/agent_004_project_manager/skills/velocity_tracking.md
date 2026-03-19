# Skill: Velocity Tracking

## Descripcion
Seguimiento continuo de la velocidad del equipo de agentes durante el sprint.
Calcula burndown, proyecta finalizacion, y genera alertas cuando la
trayectoria diverge del plan.

## Metricas Tracked

### Velocity (puntos/sprint)
- Promedio de ultimos 3 sprints
- Velocity del sprint actual (parcial)
- Tendencia: ascendente, estable, descendente

### Burndown
- Puntos totales planificados
- Puntos completados a la fecha
- Puntos restantes
- Tasa diaria (puntos/dia)
- Linea ideal vs linea real

### Proyeccion
```
puntos_por_dia = puntos_completados / dias_transcurridos
proyeccion_final = puntos_por_dia * dias_totales
completion_pct = proyeccion_final / puntos_planificados * 100
```

## Umbrales de Alerta
```
on_track:      completion_pct >= 80%  -> No action
at_risk:       completion_pct 60-79%  -> WARNING al Orchestrator
off_track:     completion_pct 40-59%  -> CRITICAL — sugerir reduccion de scope
failing:       completion_pct < 40%   -> EMERGENCY — escalar al PO
```

## Formato Burndown Chart (Mermaid)
```mermaid
xychart-beta
    title "Sprint 5 Burndown"
    x-axis ["D1","D2","D3","D4","D5","D6","D7","D8","D9","D10"]
    y-axis "Story Points" 0 --> 40
    line "Ideal" [40,36,32,28,24,20,16,12,8,0]
    line "Actual" [40,38,35,30,28,25]
```

## Reglas de Reporting
1. **No reportar si todo va bien** — solo si hay desviacion > 15%
2. Si velocity actual > 120% del promedio, tambien alertar (posible deuda tecnica)
3. Reportar cada vez que un hito del sprint se completa (no periodicamente)
4. Incluir siempre la proyeccion en cada reporte
5. Si el sprint va a fallar, incluir opciones: reducir scope, extender, etc.

## Output
```json
{
  "sprint_id": "SPR-005",
  "day": 6,
  "burndown": {
    "total": 34,
    "completed": 20,
    "remaining": 14,
    "daily_rate": 3.33
  },
  "projection": {
    "estimated_completion": 33.3,
    "planned": 34,
    "completion_pct": 98,
    "on_track": true
  },
  "velocity": {
    "current_sprint": 33.3,
    "average_3_sprints": 40,
    "trend": "stable"
  }
}
```

## Metricas de Exito
- Precision de proyeccion a mitad de sprint > 85%
- Alertas generadas con antelacion suficiente para actuar (> 3 dias)
- 0 reportes innecesarios (sin desviacion significativa)
