# Skill: Backlog Metrics

## Descripcion
Calculo y reporte de metricas de salud del backlog. Provee visibilidad
sobre completitud, calidad, flujo y deuda tecnica del backlog para
informar decisiones del Product Owner y Project Manager.

## Responsabilidades
- Calcular metricas de completitud, calidad, flujo y deuda
- Generar reportes periodicos (por sprint y on-demand)
- Detectar tendencias negativas y emitir alertas tempranas
- Proveer datos para el dashboard del Project Manager
- Comparar metricas entre sprints para medir mejora

## Metricas de Completitud (Completeness Score)

### Formula
```
completeness_score = (
  historias_con_ACs * 0.30 +
  historias_con_BR_link * 0.25 +
  historias_con_UC_link * 0.20 +
  historias_con_prioridad * 0.15 +
  historias_con_estimacion * 0.10
) / total_historias_activas * 100
```

### Umbrales
- >= 90%: Saludable (verde)
- 70-89%: Aceptable con observaciones (amarillo)
- < 70%: Critico, requiere accion inmediata (rojo)

## Metricas de Calidad (Quality Score)

### Formula
```
quality_score = 100 - (
  tasa_duplicados * 30 +
  tasa_rechazos_review * 25 +
  tasa_renormalizacion * 20 +
  tasa_sin_AC_negativo * 15 +
  tasa_historias_vagas * 10
)
```

### Indicadores
- Tasa de duplicados: duplicados detectados / total ingresadas
- Tasa de rechazos: historias rechazadas en review / total revisadas
- Tasa de renormalizacion: historias que volvieron a normalizarse / total
- Historias vagas: marcadas como "needs_clarification" / total

## Metricas de Flujo

### Velocity
- Historias completadas por sprint (promedio ultimos 5 sprints)
- Story points completados por sprint (si se usan)
- Tendencia: creciente, estable, decreciente

### Lead Time
- Tiempo promedio desde ingreso hasta completada
- Desglose por fase: normalization, review, ready, in_progress, done
- Identificar cuellos de botella (fase con mayor tiempo)

### Throughput
- Historias ingresadas vs completadas por sprint
- Si ingresan mas de las que se completan: backlog creciente (alerta)

## Metricas de Deuda Tecnica
- Historias tipo "tech-debt" pendientes
- Ratio feature/tech-debt (objetivo: 80/20 o mejor)
- Edad promedio de tech-debt pendiente
- Tech-debt vinculada a historias bloqueadas

## Output del Reporte
```json
{
  "report_date": "2026-03-16",
  "sprint": "sprint-05",
  "completeness_score": 87,
  "quality_score": 92,
  "total_stories": 156,
  "stories_by_status": {
    "draft": 5, "normalized": 12, "reviewed": 8,
    "ready": 15, "in_progress": 6, "done": 98,
    "duplicate": 7, "rejected": 5
  },
  "velocity": {
    "current_sprint": 18,
    "avg_5_sprints": 16.4,
    "trend": "improving"
  },
  "lead_time_avg_days": 8.3,
  "tech_debt_ratio": 0.15,
  "health_issues": [
    {"severity": "warning", "message": "12 historias sin vinculacion a BR"},
    {"severity": "info", "message": "Velocity mejorando 10% vs sprint anterior"}
  ]
}
```

## Reglas
1. Calcular metricas al menos una vez al final de cada sprint
2. Publicar reporte al dashboard via message bus
3. Si completeness_score < 70%, notificar al PO como urgente
4. Si velocity cae >20% entre sprints, alertar al PM
5. Si tech-debt ratio > 30%, recomendar sprint de estabilizacion
6. Mantener historial de metricas para analisis de tendencias
7. No alterar historias durante el calculo de metricas (read-only)
