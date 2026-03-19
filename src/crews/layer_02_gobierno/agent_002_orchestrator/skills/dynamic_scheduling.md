# Skill: Dynamic Scheduling

## Descripcion
Asignacion dinamica de tareas a agentes basada en prioridad WSJF, dependencias,
disponibilidad de agentes, y capacidad actual. El scheduling se re-evalua
continuamente ante cambios de prioridad o fallos de agentes.

## Responsabilidades
- Mantener la cola de tareas priorizada segun scoring WSJF del Product Owner
- Evaluar dependencias antes de asignar (hard deps bloquean, soft deps permiten mock)
- Asignar tareas al agente optimo segun skill, carga, y tasa de exito historica
- Re-priorizar en tiempo real cuando el PO cambia prioridades
- Manejar tareas fallidas: re-encolar con prioridad incrementada

## Algoritmo de Asignacion
```
PARA CADA tarea en cola (ordenada por WSJF desc):
  1. Consultar dependency_graph(action="check", task_id=tarea.id)
  2. SI bloqueada por hard dep -> marcar "blocked", continuar
  3. SI tiene soft dep sin resolver -> flag "mock_first"
  4. Buscar agentes disponibles: agent_registry(action="by_layer", layer=tarea.layer)
  5. Filtrar agentes con status="idle" o con cola < 3
  6. Ordenar por: (carga_actual ASC, tasa_exito DESC, contexto_modulo DESC)
  7. Asignar al primer agente del ranking
  8. Publicar via message_bus(stream="task_dispatch")
  9. Actualizar task_queue con nueva asignacion
```

## Input
- Backlog priorizado (del Product Owner via context_manager_api)
- Estado de agentes (del Agent Registry)
- Grafo de dependencias (del DependencyGraphTool)
- Historial de rendimiento por agente

## Output
```json
{
  "scheduled": [
    {"task_id": "TSK-042", "assigned_to": "agent_016", "priority": 1, "mock_first": false},
    {"task_id": "TSK-043", "assigned_to": "agent_017", "priority": 2, "mock_first": true}
  ],
  "blocked": [
    {"task_id": "TSK-044", "blocked_by": ["TSK-041"], "reason": "hard dependency"}
  ],
  "deferred": [
    {"task_id": "TSK-050", "reason": "no agents available in layer_07"}
  ]
}
```

## Reglas
1. Nunca asignar una tarea con hard dependency no resuelta — sin excepciones
2. Re-evaluar scheduling cada vez que un agente cambia de estado
3. Si una tarea lleva > 3 reasignaciones, escalar al humano
4. Tareas del sprint actual tienen prioridad sobre tareas del backlog
5. Mantener un buffer de 20% de capacidad (no asignar el 100% de agentes)

## Metricas de Exito
- Tiempo medio de asignacion < 5 segundos desde que la tarea llega a la cola
- Tasa de asignaciones exitosas (tarea completada sin reasignacion) > 90%
- Utilizacion de agentes entre 60-80% (no saturar, no desperdiciar)
