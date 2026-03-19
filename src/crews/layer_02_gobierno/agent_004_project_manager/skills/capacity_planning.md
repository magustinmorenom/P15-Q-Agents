# Skill: Capacity Planning

## Descripcion
Planificacion de la capacidad del sistema de agentes. Determina cuantos
agentes estan disponibles, cuanto trabajo pueden absorber, y cuando es
necesario escalar o reducir recursos.

## Dimensiones de Capacidad

### 1. Capacidad por Agente
Cada agente tiene una capacidad limitada por:
- **max_iter**: Iteraciones maximas por tarea (configurado en crew.py)
- **concurrent_tasks**: Tareas simultaneas (generalmente 1)
- **avg_task_duration**: Tiempo promedio por tarea (historico)
- **error_rate**: Tasa de error que reduce capacidad efectiva

```
capacidad_efectiva_agente = (1 - error_rate) * (1 / avg_task_duration)
```

### 2. Capacidad por Layer
```
capacidad_layer = sum(capacidad_efectiva_agente for agent in layer)
```

### 3. Capacidad del Sistema
```
capacidad_sistema = sum(capacidad_layer for layer in layers)
capacidad_planificable = capacidad_sistema * 0.80  # 20% buffer
```

## Modelo de Capacidad
```json
{
  "timestamp": "2026-03-16T14:00:00Z",
  "system": {
    "total_agents": 27,
    "active_agents": 22,
    "paused_agents": 3,
    "error_agents": 2,
    "utilization_pct": 68
  },
  "by_layer": [
    {
      "layer": "layer_07_ejecucion",
      "agents": 4,
      "active": 4,
      "queue_depth": 12,
      "avg_wait_time_min": 8,
      "bottleneck": true
    },
    {
      "layer": "layer_04_discovery",
      "agents": 4,
      "active": 2,
      "queue_depth": 1,
      "avg_wait_time_min": 0,
      "bottleneck": false
    }
  ]
}
```

## Deteccion de Bottlenecks
Un layer es bottleneck cuando:
- queue_depth > 2x la cantidad de agentes activos
- avg_wait_time > 10 minutos
- Otros layers estan idle esperando output de este layer

## Estrategias de Escalamiento
1. **Rebalanceo**: Mover tareas cross-layer si hay agentes compatibles
2. **Priorizacion**: Enfocar agentes del bottleneck en tareas criticas
3. **Buffer Deployment**: Usar el 20% buffer para reforzar bottleneck
4. **Escalamiento**: Si el bottleneck persiste > 2 sprints, sugerir agregar agente

## Reglas
1. Nunca planificar al 100% — siempre mantener 20% buffer minimo
2. Identificar bottleneck en las primeras 48h del sprint
3. Si un layer tiene > 50% idle, evaluar si hay tareas reasignables
4. Capacidad se recalcula al inicio del sprint y ante cambios de estado
5. Si la utilizacion supera 90% por mas de 4h, alertar

## Metricas de Exito
- Utilizacion promedio del sistema entre 60-80%
- Bottlenecks identificados en < 48h
- Buffer utilizado < 80% (margen suficiente)
- Tiempo de espera promedio < 10 minutos por tarea
