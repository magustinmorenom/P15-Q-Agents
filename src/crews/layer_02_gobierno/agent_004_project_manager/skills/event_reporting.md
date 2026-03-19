# Skill: Event-Driven Reporting

## Descripcion
Generacion de reportes basada en eventos, no en calendarios. Los reportes
se generan SOLO cuando hay informacion accionable que comunicar. Elimina
el ruido de reportes periodicos vacios.

## Filosofia
"Si no es accionable, no es un reporte."

Un reporte se genera cuando ocurre un evento significativo. No se generan
reportes de estado rutinarios sin novedad. Los stakeholders reciben
informacion solo cuando necesitan tomar una decision o estar al tanto
de un cambio relevante.

## Eventos que Disparan Reportes

### Sprint Events
- **Sprint Started**: Plan del sprint con goal, stories, capacidad
- **Sprint Goal at Risk**: Proyeccion < 80% de completion
- **Sprint Completed**: Resultados, velocity, retrospectiva automatica
- **Scope Changed**: Historias agregadas o removidas mid-sprint

### Risk Events
- **New High Risk**: Riesgo con score >= 13 identificado
- **Risk Materialized**: Un riesgo se convirtio en problema real
- **Risk Mitigated**: Un riesgo alto fue exitosamente mitigado

### Milestone Events
- **Module Completed**: Un modulo completo paso validacion
- **Release Ready**: Release candidata lista para validacion del PO
- **Blocker Detected**: Dependencia bloqueante sin resolucion

### System Events
- **Agent Down**: Agente critico en error prolongado
- **Throughput Drop**: Velocity cae > 30% respecto a promedio
- **Recovery**: Sistema recuperado despues de un incidente

## Estructura del Reporte
```json
{
  "report_id": "RPT-2026-03-16-004",
  "event_type": "sprint_goal_at_risk",
  "timestamp": "2026-03-16T14:00:00Z",
  "severity": "WARNING",
  "summary": "Sprint 5 goal at risk — projected 72% completion",
  "details": {
    "sprint_id": "SPR-005",
    "planned_points": 34,
    "completed_points": 15,
    "projected_completion": 24.5,
    "days_remaining": 4
  },
  "action_required": "Considerar reducir scope: remover US-048 (5 pts)",
  "audience": ["agent_002", "agent_003"],
  "delivered_via": ["message_bus", "dashboard"]
}
```

## Reglas
1. NUNCA generar reporte sin evento disparador
2. Cada reporte tiene exactamente 1 "action_required" (que hacer)
3. Audiencia definida: no broadcast — solo a quien necesita saber
4. Severidad alineada con el sistema de alertas de Mission Control
5. Incluir siempre contexto suficiente para tomar la decision

## Canales de Entrega
- **message_bus**: Para agentes que necesitan actuar
- **dashboard**: Para visibilidad general (via WebSocket)
- **context_manager**: Para registro persistente (via file_writer)

## Anti-Patrones (NO hacer)
- Reporte diario de estado sin novedad
- Reporte con 10 metricas pero sin conclusion
- Reporte sin accion sugerida
- Broadcast a todos los agentes cuando solo 2 necesitan saber

## Metricas de Exito
- 100% de reportes tienen action_required
- < 5% de reportes ignorados (sin accion tomada despues de recibir)
- 0 reportes generados sin evento disparador
- Stakeholder satisfaction > 4/5 en relevancia de reportes
