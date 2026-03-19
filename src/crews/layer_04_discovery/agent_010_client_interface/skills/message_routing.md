# Skill: Message Routing

## Descripcion
Enrutamiento inteligente de mensajes entre la fabrica de agentes y el cliente.
Selecciona el canal optimo (Telegram, Email, Plataforma) segun tipo de mensaje,
urgencia, horario y preferencias del cliente.

## Responsabilidades
- Clasificar mensajes salientes por tipo y urgencia
- Seleccionar canal optimo segun reglas predefinidas
- Verificar disponibilidad del canal antes de enviar
- Registrar cada mensaje enviado/recibido en el context manager
- Parsear mensajes entrantes del cliente y enrutarlos al agente correcto

## Input
- Mensaje a enviar con metadata: `{agent_origen, tipo, urgencia, contenido, adjuntos}`
- Mensaje recibido del cliente: `{canal, timestamp, contenido_raw}`
- Configuracion de canales: `{canales_activos, preferencias_cliente, horarios}`

## Output
Resultado de enrutamiento:
```json
{
  "message_id": "MSG-2026-0316-001",
  "direction": "outbound",
  "channel_selected": "telegram",
  "reason": "urgencia_alta + sin_adjuntos",
  "status": "delivered",
  "timestamp": "2026-03-16T10:30:00Z",
  "retry_count": 0
}
```

## Reglas de Seleccion de Canal

| Tipo de Mensaje         | Urgencia | Canal Primario | Canal Fallback |
|-------------------------|----------|----------------|----------------|
| Pregunta simple         | Alta     | Telegram       | Email          |
| Pregunta simple         | Baja     | Email          | Plataforma     |
| Entregable formal       | Cualquier| Email          | Plataforma     |
| Solicitud de aprobacion | Alta     | Telegram+Email | Plataforma     |
| Notificacion de estado  | Baja     | Email          | —              |
| Item con adjuntos       | Cualquier| Plataforma     | Email          |

## Reglas de Parseo de Mensajes Entrantes
1. Detectar keywords de aprobacion: "ok", "aprobado", "de acuerdo", "adelante"
2. Detectar keywords de rechazo: "no", "rechazado", "cambiar", "revisar"
3. Extraer IDs mencionados: US-NNN, BR-NNN, UC-NNN, CS-NNN
4. Detectar preguntas (signos de interrogacion, "como", "cuando", "por que")
5. Clasificar sentimiento general: positivo, neutro, negativo

## Manejo de Errores
- Canal no disponible: intentar canal fallback
- Mensaje no entregado: reintentar hasta 3 veces con backoff exponencial
- Parseo ambiguo: marcar como "requiere_revision_humana"
- Cliente no reconocido: escalar al Project Manager

## Ejemplo de Flujo
```
1. Functional Analyst necesita validar requisito con cliente
2. Publica en message_bus: {to: "client_interface", type: "question", urgency: "high"}
3. Client Interface selecciona Telegram (urgencia alta, sin adjuntos)
4. Verifica rate limit: 3/5 mensajes usados en ventana actual → OK
5. Verifica horario: 14:30 (dentro de ventana) → OK
6. Envia via TelegramBotTool
7. Registra en ContextManager: MSG-2026-0316-042
8. Inicia tracking de respuesta con SLA=4h
```
