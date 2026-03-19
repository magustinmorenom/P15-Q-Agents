# Skill: Load Balancing

## Descripcion
Balanceo de carga dinamico entre agentes. Monitorea la carga de cada agente,
detecta desbalances, y redistribuye tareas pendientes para maximizar
throughput sin saturar ningun agente.

## Responsabilidades
- Medir carga de cada agente: tareas en cola, iteraciones consumidas, tiempo
- Detectar agentes sobrecargados (> 5 tareas en cola o > 80% iteraciones)
- Detectar agentes subutilizados (0 tareas y status idle > 3 minutos)
- Mover tareas pendientes de sobrecargados a subutilizados del mismo tipo
- Nunca interrumpir una tarea en ejecucion para rebalancear

## Metricas de Carga por Agente
```json
{
  "agent_id": "agent_016",
  "queue_size": 7,
  "current_task": "TSK-042",
  "iterations_used": 6,
  "max_iterations": 10,
  "avg_task_duration_minutes": 4.5,
  "error_rate_last_10": 0.1,
  "load_score": 0.82
}
```

## Calculo de Load Score
```
load_score = (
    0.4 * (queue_size / max_queue) +
    0.3 * (iterations_used / max_iterations) +
    0.2 * (1 - idle_time_ratio) +
    0.1 * error_rate_last_10
)
```

Rangos:
- 0.0 - 0.3: Subutilizado (candidato a recibir tareas)
- 0.3 - 0.7: Optimo (no tocar)
- 0.7 - 0.9: Sobrecargado (mover tareas pendientes)
- 0.9 - 1.0: Critico (mover tareas + alertar)

## Algoritmo de Rebalanceo
```
1. Calcular load_score para todos los agentes
2. Identificar sobrecargados (score > 0.7) y subutilizados (score < 0.3)
3. Para cada sobrecargado:
   a. Tomar tareas pendientes (NO la tarea actual)
   b. Buscar subutilizado del mismo tipo/layer
   c. Si existe: mover tarea, actualizar cola
   d. Si no existe: mantener y alertar
4. Publicar rebalanceo via message_bus
5. Actualizar metricas
```

## Reglas de Seguridad
1. NUNCA interrumpir tarea en ejecucion — solo mover las pendientes
2. NUNCA mover mas del 50% de la cola de un agente en un solo rebalanceo
3. Esperar 60 segundos entre rebalanceos del mismo agente (evitar oscilacion)
4. Si no hay agente subutilizado compatible, NO forzar el movimiento
5. Registrar cada movimiento con motivo para auditoria

## Output
```json
{
  "timestamp": "2026-03-16T14:40:00Z",
  "rebalances": [
    {
      "task_id": "TSK-048",
      "from_agent": "agent_016",
      "to_agent": "agent_020",
      "reason": "agent_016 load_score=0.85, agent_020 load_score=0.15"
    }
  ],
  "system_utilization": 0.62,
  "overloaded_agents": 1,
  "underutilized_agents": 3
}
```

## Metricas de Exito
- Utilizacion promedio del sistema entre 60-80%
- Desviacion estandar de load_score entre agentes del mismo tipo < 0.2
- Rebalanceo ejecutado en < 10 segundos
- 0 tareas en ejecucion interrumpidas
