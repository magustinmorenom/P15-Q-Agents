# Skill: Scope Drift Detection

## Descripcion
Deteccion temprana de scope creep en el proyecto. Analiza cambios en el
backlog, requerimientos emergentes y tareas no planificadas para identificar
crecimiento descontrolado del scope.

## Responsabilidades
- Monitorear cambios en el backlog post-planning
- Cuantificar scope agregado vs scope original
- Identificar fuentes recurrentes de scope creep
- Calcular impacto en timeline y recursos
- Recomendar aceptar, renegociar o rechazar cada adicion

## Senales de Scope Creep

### Nivel 1: Informativo
- Nueva user story agregada al backlog (no necesariamente al sprint)
- Criterio de aceptacion modificado levemente
- Task tecnica descubierta durante implementacion

### Nivel 2: Preocupante
- User story agregada al sprint actual post-planning
- Feature "pequena" que implica >5 story points
- Cambio de prioridades que desplaza stories planificadas
- Nuevo bounded context no contemplado en SAD

### Nivel 3: Critico
- Scope total del sprint crece >20% post-planning
- Requerimiento "urgente" reemplaza >30% del sprint
- Cambio fundamental en modelo de dominio mid-sprint
- Stakeholder solicita cambio que invalida trabajo completado

## Input
```yaml
scope_check:
  sprint_id: "S05"
  planning_snapshot: "S05_planning_2026-03-01"
  current_date: "2026-03-16"
  backlog_source: "context_manager"
```

## Output
```json
{
  "scope_drift": {
    "sprint": "S05",
    "original_scope": {
      "stories": 12,
      "story_points": 48,
      "features": 3
    },
    "current_scope": {
      "stories": 15,
      "story_points": 62,
      "features": 4
    },
    "drift_percentage": 29.2,
    "drift_level": "CRITICAL",
    "additions": [
      {
        "item": "US-078: Integrate payment gateway retry logic",
        "added_date": "2026-03-08",
        "story_points": 8,
        "source": "Production incident response",
        "impact": "Displaced US-065 from sprint",
        "recommendation": "ACCEPT (production impact justifies)"
      },
      {
        "item": "US-082: Add admin dashboard export feature",
        "added_date": "2026-03-10",
        "story_points": 5,
        "source": "Stakeholder request",
        "impact": "No story displaced, adds to load",
        "recommendation": "DEFER to S06 (not critical path)"
      }
    ],
    "trend": "accelerating",
    "timeline_impact_days": 4,
    "recommendations": [
      "Defer US-082 to S06 to recover 5 SP of capacity",
      "Institute change request freeze for last 5 days of sprint",
      "Review scope creep sources with PM for systemic fix"
    ]
  }
}
```

## Reglas
1. Siempre comparar contra snapshot del sprint planning (inmutable)
2. Drift se calcula en story points, no en cantidad de stories
3. Tasks tecnicas descubiertas no cuentan como scope creep si estan dentro del SP estimado
4. Bug fixes de produccion no cuentan como scope creep (son emergencia)
5. Reclasificar una story existente (cambiar SP) SI cuenta como drift
6. Drift >10% genera alerta automatica al PM
7. Drift >25% genera alerta a PM + CTO con recomendacion de re-planning
8. Registrar fuente de cada adicion para identificar patrones
9. No proponer eliminar scope — solo recomendar diferir o renegociar
10. Trend se calcula con datos de ultimos 3 sprints

## Ejemplo de Uso
```
1. Obtener planning snapshot via context_manager
2. Obtener backlog actual via context_manager
3. Comparar stories y story points
4. Identificar adiciones y cambios
5. Cuantificar drift porcentual
6. Calcular impacto en timeline
7. Generar recomendaciones
8. Publicar via message_bus
```
