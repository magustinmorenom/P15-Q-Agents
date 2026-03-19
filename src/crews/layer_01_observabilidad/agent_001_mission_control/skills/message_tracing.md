# Skill: Message Tracing

## Descripcion
Trazabilidad completa de mensajes inter-agente a traves del message bus.
Detecta mensajes huerfanos, congestion de colas, loops de comunicacion,
y genera grafos de flujo para visualizacion en dashboard.

## Responsabilidades
- Rastrear cada mensaje publicado en el message bus (Redis Streams)
- Verificar ACK de mensajes dentro del timeout configurado
- Detectar mensajes huerfanos (sin destino valido o sin respuesta)
- Identificar patrones anomalos: loops, congestion, rafagas
- Generar grafo de flujo de mensajes en formato Mermaid

## Input
- Lectura del message bus via `message_bus` tool
- Streams monitoreados: agent_state, task_dispatch, task_output, escalation, context_update, alert
- Configuracion de timeouts por tipo de mensaje

## Output
Reporte de trazabilidad:
```json
{
  "period": "2026-03-16T14:00:00Z/2026-03-16T14:30:00Z",
  "total_messages": 342,
  "messages_by_stream": {
    "task_dispatch": 120,
    "task_output": 95,
    "agent_state": 80,
    "context_update": 30,
    "escalation": 12,
    "alert": 5
  },
  "orphan_messages": [
    {"msg_id": "xxx", "stream": "task_dispatch", "age_seconds": 145}
  ],
  "anomalies": [
    {"type": "no_ack", "msg_id": "xxx", "severity": "warning"}
  ]
}
```

## Reglas de Deteccion de Anomalias
1. **Mensaje sin ACK > 60s**: WARNING — el agente destino puede estar saturado
2. **Mensaje sin ACK > 120s**: CRITICAL — el agente destino puede estar caido
3. **Agente enviando > 20 msgs/min**: WARNING — posible loop o mala implementacion
4. **Cola con > 20 mensajes pendientes**: WARNING — congestion incipiente
5. **Cola con > 50 mensajes pendientes**: CRITICAL — congestion severa
6. **Patron circular detectado (A->B->C->A)**: CRITICAL — loop de mensajes

## Formato Mermaid del Flujo
```mermaid
graph LR
    A001[Mission Control] -->|state_update| A002[Orchestrator]
    A002 -->|task_dispatch| A016[Code Generator]
    A016 -->|task_output| A002
    A002 -->|escalation| A001
```

## Ejemplo de Uso
```
1. Leer ultimos mensajes de cada stream via message_bus
2. Para cada mensaje, verificar si tiene ACK correspondiente
3. Calcular metricas por stream y por agente
4. Detectar patrones anomalos segun reglas
5. Generar grafo Mermaid del flujo
6. Publicar reporte via websocket_push
```

## Metricas de Exito
- 100% de mensajes trazados
- Deteccion de loops en < 60 segundos
- Reporte generado cada 30 segundos
