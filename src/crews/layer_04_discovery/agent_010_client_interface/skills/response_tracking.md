# Skill: Response Tracking

## Descripcion
Seguimiento de respuestas pendientes del cliente con SLAs diferenciados,
escalamiento automatico progresivo y metricas de comunicacion. Garantiza
que ningun mensaje quede sin respuesta y que los bloqueos por falta de
feedback se detecten temprano.

## Responsabilidades
- Registrar cada mensaje enviado que espera respuesta
- Asignar SLA segun tipo de mensaje
- Monitorear tiempos y disparar acciones en umbrales definidos
- Enviar reminders automaticos al cliente
- Escalar al Project Manager cuando se supera el SLA
- Mantener metricas historicas de respuesta

## Input
- Mensaje enviado con expectativa de respuesta:
  `{message_id, tipo, canal, timestamp_envio, sla_horas}`
- Respuesta recibida (cuando llega):
  `{message_id_original, timestamp_respuesta, contenido_parseado}`

## Output
Estado de tracking:
```json
{
  "tracking_id": "TRK-2026-0316-001",
  "message_id": "MSG-2026-0316-042",
  "status": "waiting | reminded | escalated | resolved | blocked",
  "sla_hours": 4,
  "elapsed_hours": 2.5,
  "sla_percentage": 62.5,
  "next_action": "reminder_at_50_pct",
  "next_action_at": "2026-03-16T12:30:00Z"
}
```

## SLAs por Tipo de Mensaje
| Tipo de Mensaje              | SLA (horas) | Reminder al | Escalamiento al | Blocker al |
|------------------------------|-------------|-------------|------------------|------------|
| Pregunta simple              | 4           | 50% (2h)    | 100% (4h)        | 150% (6h)  |
| Solicitud de informacion     | 8           | 50% (4h)    | 100% (8h)        | 150% (12h) |
| Aprobacion de entregable     | 24          | 50% (12h)   | 100% (24h)       | 150% (36h) |
| Feedback de sprint review    | 48          | 50% (24h)   | 100% (48h)       | 150% (72h) |
| Confirmacion de datos        | 8           | 50% (4h)    | 100% (8h)        | 150% (12h) |
| Priorizacion de backlog      | 24          | 50% (12h)   | 100% (24h)       | 150% (36h) |

## Acciones por Umbral
### Al 50% del SLA — Reminder Amigable
- Enviar reminder sutil por el mismo canal original
- Formato: "Hola, queriamos recordarte que hay un item pendiente: [resumen]"
- No incrementar urgencia

### Al 100% del SLA — Escalamiento a PM
- Notificar al Project Manager via message bus
- Cambiar estado a "escalated"
- PM decide si contactar al cliente directamente o ajustar plan

### Al 150% del SLA — Marcar como Blocker
- Marcar como blocker en el backlog
- Notificar a todos los agentes dependientes
- El sprint planning debe considerar este bloqueo
- Opcional: segundo intento de contacto por canal diferente

## Reglas
1. Todo mensaje que espera respuesta DEBE tener tracking activo
2. Los SLAs se cuentan solo en horario de contacto (pausar fuera de horario)
3. Fines de semana no cuentan para el SLA salvo configuracion explicita
4. Si el cliente responde parcialmente, resetear SLA solo para la parte resuelta
5. Respuestas automaticas (out of office) no cuentan como respuesta
6. Mantener historial de los ultimos 90 dias para calcular metricas
7. Si el cliente tiene patron de respuesta lento, ajustar SLAs hacia arriba

## Metricas
- Tiempo promedio de respuesta (global y por tipo)
- Tasa de respuesta dentro de SLA
- Numero de escalamientos por semana
- Items actualmente bloqueados por falta de respuesta
- Tendencia: mejorando o empeorando la comunicacion

## Ejemplo de Flujo
```
1. Se envia pregunta al cliente (SLA = 4 horas)
2. t+0h: Tracking iniciado, status = "waiting"
3. t+2h: 50% del SLA → enviar reminder por Telegram
4. t+2.5h: Cliente responde "dale, aprobado"
5. Parsear respuesta → clasificar como "aprobacion"
6. Status = "resolved", response_time = 2.5h
7. Notificar al agente solicitante con respuesta parseada
8. Actualizar metricas historicas
```
