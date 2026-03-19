# Skill: Rate Limiting

## Descripcion
Control de frecuencia de comunicacion con el cliente para evitar saturacion.
Implementa ventanas de tiempo, colas de prioridad y reglas de agrupacion
de mensajes para mantener una cadencia de comunicacion saludable.

## Responsabilidades
- Controlar el numero maximo de mensajes por ventana de tiempo
- Encolar mensajes que exceden el limite con prioridad
- Agrupar mensajes similares cuando es posible
- Respetar horarios de contacto del cliente
- Manejar excepciones para emergencias

## Input
- Mensaje a enviar: `{tipo, urgencia, contenido, agente_origen}`
- Estado actual del rate limiter: `{mensajes_enviados, ventana_actual, cola}`
- Configuracion: `{max_por_hora, horario_contacto, zona_horaria}`

## Output
Decision de rate limiting:
```json
{
  "action": "send_now | queue | batch | reject",
  "reason": "within_limit | rate_exceeded | outside_hours | emergency_override",
  "queue_position": null,
  "estimated_send_time": "2026-03-16T09:00:00Z",
  "batch_id": null
}
```

## Configuracion por Defecto
- Maximo mensajes por hora: 5
- Maximo mensajes por dia: 20
- Horario de contacto: 09:00 - 18:00 (zona del cliente)
- Ventana de batching: 15 minutos (agrupar mensajes del mismo tema)
- Cooldown post-emergencia: 30 minutos sin mensajes no-criticos

## Reglas de Prioridad en Cola
1. EMERGENCY: bypass total — se envia siempre, sin importar rate limit ni horario
2. HIGH: puede usar hasta el 80% del rate limit restante
3. MEDIUM: se encola si queda menos del 40% del rate limit
4. LOW: se encola si queda menos del 60% del rate limit
5. INFO: se agrupa en batch diario (resumen de estado)

## Algoritmo de Batching
Cuando hay multiples mensajes del mismo tipo en cola:
1. Agrupar por tema/modulo/historia
2. Generar un unico mensaje consolidado
3. Enviar como digest: "Hay 3 items pendientes de tu aprobacion: [lista]"
4. Cada item mantiene su tracking individual de respuesta

## Reglas
1. Nunca exceder max_por_hora salvo EMERGENCY
2. Nunca contactar fuera de horario salvo EMERGENCY
3. Si el rate limit se excedio, encolar con estimacion de envio
4. Mensajes en cola mas de 24 horas se escalan al Project Manager
5. Despues de un EMERGENCY, aplicar cooldown de 30 minutos
6. Registrar cada decision de rate limiting para auditorias
7. Si el cliente pidio explicitamente "no molestar", respetar hasta nueva indicacion

## Metricas
- Mensajes enviados vs encolados por hora
- Tiempo promedio en cola
- Tasa de batching (mensajes agrupados / total)
- Excepciones de emergencia por semana
- Satisfaccion de comunicacion (basada en response rate del cliente)

## Ejemplo
```
Estado: 4/5 mensajes enviados esta hora
Llega mensaje urgencia MEDIUM del Functional Analyst
→ Queda 1/5 = 20% disponible < 40% → QUEUE
→ Posicion en cola: 1
→ Siguiente ventana en 23 minutos
→ Respuesta: {action: "queue", estimated_send_time: "2026-03-16T11:00:00Z"}
```
