# Skill: Agent Monitoring

## Descripcion
Monitoreo continuo del estado de todos los agentes del sistema Q-Agents.
Recolecta metricas de estado, detecta agentes en problemas, y genera
snapshots consolidados para el dashboard en tiempo real.

## Responsabilidades
- Consultar el Agent Registry cada 30 segundos para obtener estado actual
- Clasificar agentes por estado: active, idle, waiting, error, paused
- Detectar transiciones de estado anomalas (ej: active -> error sin warning)
- Calcular tiempo en estado actual para cada agente
- Generar snapshots consolidados del sistema

## Input
- Consulta al Agent Registry via `agent_registry` tool (action: "list")
- Filtros opcionales por layer o status
- Historial de snapshots previos para comparacion

## Output
Snapshot JSON con la siguiente estructura:
```json
{
  "timestamp": "2026-03-16T14:30:00Z",
  "agent_states": [
    {
      "agent_id": "agent_001",
      "agent_name": "Mission Control",
      "layer": "layer_01_observabilidad",
      "status": "active",
      "current_task": "monitor_agents",
      "time_in_state_seconds": 120,
      "iterations_used": 3,
      "max_iterations": 10
    }
  ],
  "summary": {
    "total_agents": 27,
    "active": 15,
    "idle": 8,
    "waiting": 2,
    "error": 1,
    "paused": 1
  },
  "anomalies": []
}
```

## Reglas
1. Nunca dejar de monitorear — si el registry no responde, registrar como anomalia
2. Agente en estado "error" por mas de 60s genera alerta WARNING automatica
3. Agente en estado "error" por mas de 180s genera alerta CRITICAL
4. Mas de 3 agentes en "error" simultaneo genera EMERGENCY
5. Agente "idle" por mas de 5 minutos en horario activo genera WARNING
6. Cada snapshot se publica via WebSocket al dashboard
7. Mantener historial de ultimos 100 snapshots para analisis de tendencias

## Ejemplo de Uso
```
1. Consultar agent_registry(action="list")
2. Comparar con snapshot anterior
3. Detectar cambios de estado
4. Clasificar anomalias
5. Publicar via websocket_push(event_type="agent_update", data=snapshot)
6. Si hay anomalias, publicar via message_bus al stream "alert"
```

## Metricas de Exito
- Latencia de deteccion < 30 segundos
- Cobertura: 100% de agentes monitoreados
- Falsos positivos < 5%
