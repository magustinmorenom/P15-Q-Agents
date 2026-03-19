# Skill: Reprioritization

## Descripcion
Re-priorizacion en tiempo real del backlog y las tareas en cola cuando el
Product Owner cambia prioridades, aparecen bugs criticos, o las condiciones
del sistema cambian. El Orchestrator ajusta el plan sin detener la fabrica.

## Responsabilidades
- Recibir cambios de prioridad del Product Owner via message_bus
- Evaluar impacto del cambio en las asignaciones actuales
- Re-ordenar la cola de tareas segun nuevas prioridades
- Reasignar agentes si la nueva prioridad lo requiere
- Notificar a todos los agentes afectados por el cambio
- Mantener trazabilidad del cambio (quien pidio, cuando, por que)

## Triggers de Re-priorizacion
1. **PO cambia WSJF de una historia**: Re-ordenar cola
2. **Bug critico reportado**: Insertar al frente de la cola, asignar inmediatamente
3. **Deadline externo**: Priorizar modulo afectado
4. **Agente falla repetidamente**: Mover sus tareas a otro y re-priorizar
5. **Nuevo requerimiento del cliente**: Evaluar impacto y re-ordenar

## Protocolo de Re-priorizacion
```
1. Recibir evento de cambio de prioridad
2. Snapshot del estado actual (cola, asignaciones, dependencias)
3. Calcular nuevo ordenamiento de la cola
4. Identificar conflictos:
   - Tarea en ejecucion que pierde prioridad: NO interrumpir, dejar terminar
   - Tarea bloqueada por nueva prioridad alta: escalar bloqueo
   - Agente reasignable: mover tareas pendientes
5. Aplicar cambios atomicamente
6. Notificar agentes afectados via message_bus
7. Registrar cambio con trazabilidad completa
```

## Impacto Analysis
Antes de aplicar un cambio de prioridad, evaluar:
```json
{
  "change_request": {
    "source": "agent_003 (Product Owner)",
    "action": "reprioritize",
    "target": "TSK-055",
    "new_priority": 1,
    "old_priority": 4
  },
  "impact": {
    "tasks_displaced": ["TSK-042", "TSK-043"],
    "agents_affected": ["agent_016", "agent_017"],
    "estimated_delay_other_tasks": "2h",
    "dependencies_impacted": ["TSK-060 (blocked by TSK-055)"]
  }
}
```

## Reglas
1. NUNCA interrumpir tarea en ejecucion por cambio de prioridad
2. Bug critico (severity=P0) siempre va al frente — sin analisis de impacto
3. Cambios de prioridad del PO tienen precedencia sobre el scheduling automatico
4. Maximo 3 re-priorizaciones por hora del mismo modulo (evitar thrashing)
5. Registrar CADA cambio con: quien, cuando, que, por que, impacto estimado

## Output
```json
{
  "reprioritization_id": "REPRI-2026-03-16-002",
  "timestamp": "2026-03-16T15:00:00Z",
  "trigger": "PO changed priority of TSK-055",
  "changes_applied": [
    {"task_id": "TSK-055", "old_pos": 12, "new_pos": 1},
    {"task_id": "TSK-042", "old_pos": 1, "new_pos": 2}
  ],
  "agents_notified": ["agent_016", "agent_017"],
  "estimated_impact": "TSK-042 delayed ~45 minutes"
}
```

## Metricas de Exito
- Re-priorizacion aplicada en < 15 segundos desde el trigger
- 100% de cambios registrados con trazabilidad
- 0 tareas en ejecucion interrumpidas por re-priorizacion
- Thrashing rate < 5% (re-priorizaciones revertidas)
