# Skill: Alert Escalation

## Descripcion
Sistema de clasificacion y escalamiento de alertas. Determina la severidad
de cada problema detectado y lo escala al nivel adecuado: dashboard,
orchestrator, o humano. Implementa politicas de escalamiento progresivo.

## Responsabilidades
- Clasificar alertas por severidad: INFO, WARNING, CRITICAL, EMERGENCY
- Aplicar politicas de escalamiento segun severidad y tiempo sin resolver
- Notificar al dashboard (siempre), orchestrator (WARNING+), humano (EMERGENCY)
- Registrar historial de alertas para analisis de tendencias
- Implementar deduplicacion: no repetir la misma alerta en menos de 5 minutos

## Niveles de Severidad

### INFO
- Cambios de estado normales
- Metricas dentro de rango esperado
- Accion: Registrar en log, publicar a dashboard
- Ejemplo: "Agent 016 cambio de idle a active"

### WARNING
- Agente idle > 5 minutos en horario activo
- Mensaje sin ACK > 60 segundos
- Cola con > 20 mensajes pendientes
- Velocidad de sprint < 70% de lo planificado
- Accion: Publicar a dashboard + notificar al Orchestrator
- Ejemplo: "Agent 006 idle por 7 minutos — posible bloqueo"

### CRITICAL
- Agente en estado error
- Mensaje sin ACK > 120 segundos
- Loop de mensajes detectado
- Cola con > 50 mensajes pendientes
- Accion: Dashboard + Orchestrator + registrar para review humano
- Ejemplo: "Agent 017 en error — test suite fallando repetidamente"

### EMERGENCY
- 3+ agentes en error simultaneo
- Sistema sin respuesta > 180 segundos
- Perdida de conexion con message bus o base de datos
- Accion: Dashboard + Orchestrator + NOTIFICACION INMEDIATA al humano
- Ejemplo: "5 agentes en error — posible falla de infraestructura"

## Politica de Escalamiento Progresivo
```
T+0:     Alerta generada -> Publicar a dashboard
T+60s:   Si WARNING no resuelta -> Notificar Orchestrator
T+180s:  Si WARNING no resuelta -> Promover a CRITICAL
T+300s:  Si CRITICAL no resuelta -> Promover a EMERGENCY
T+0:     EMERGENCY directa -> Notificacion humana inmediata
```

## Deduplicacion
- Misma alerta (mismo agente + mismo tipo) no se repite en 5 minutos
- Si la condicion persiste despues de 5 minutos, se re-emite con nota "persistente"
- Alertas resueltas generan notificacion de resolucion automatica

## Output
```json
{
  "alert_id": "ALT-2026-03-16-001",
  "timestamp": "2026-03-16T14:32:15Z",
  "severity": "CRITICAL",
  "affected_agent": "agent_017",
  "description": "Agent en estado error por 145 segundos",
  "suggested_action": "Reiniciar agent_017, verificar test suite",
  "escalated_to": ["dashboard", "orchestrator"],
  "auto_resolved": false
}
```

## Metricas de Exito
- Tiempo de escalamiento < 5 segundos desde deteccion
- Tasa de falsos positivos < 3%
- 100% de EMERGENCY notificadas al humano
- Deduplicacion efectiva (0 alertas repetidas en ventana de 5 min)
