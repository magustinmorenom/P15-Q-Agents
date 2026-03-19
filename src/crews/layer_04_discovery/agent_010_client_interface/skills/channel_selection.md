# Skill: Channel Selection

## Descripcion
Seleccion inteligente del canal de comunicacion mas apropiado para cada
mensaje segun contexto, tipo de contenido, urgencia, preferencias del
cliente y disponibilidad del canal.

## Responsabilidades
- Evaluar cada mensaje contra la matriz de seleccion de canal
- Considerar preferencias historicas del cliente
- Verificar disponibilidad y salud de cada canal
- Aplicar reglas de fallback cuando el canal primario no esta disponible
- Adaptar formato del mensaje al canal seleccionado

## Input
- Mensaje con metadata: `{tipo, urgencia, tiene_adjuntos, longitud, formato}`
- Preferencias del cliente: `{canal_preferido, historial_respuestas}`
- Estado de canales: `{telegram: ok, email: ok, plataforma: maintenance}`

## Output
Seleccion de canal:
```json
{
  "primary_channel": "telegram",
  "fallback_channel": "email",
  "reason": "urgencia_alta + respuesta_rapida_historica_en_telegram",
  "format_adaptations": {
    "max_length": 4096,
    "supports_markdown": true,
    "supports_attachments": false
  }
}
```

## Canales Disponibles

### Telegram
- Mejor para: mensajes cortos, preguntas rapidas, notificaciones urgentes
- Limitaciones: 4096 caracteres max, adjuntos limitados, no ideal para formato largo
- Tiempo de respuesta promedio del cliente: 15-30 minutos
- Disponibilidad: 24/7 (pero respetar horarios de contacto)

### Email
- Mejor para: entregables formales, documentacion, resúmenes, aprobaciones
- Limitaciones: respuesta mas lenta, puede ir a spam
- Tiempo de respuesta promedio del cliente: 2-8 horas
- Disponibilidad: 24/7

### Plataforma (ClickUp/Jira/Custom)
- Mejor para: items con adjuntos, hilos de discusion, revision detallada
- Limitaciones: requiere login del cliente, mas friccion
- Tiempo de respuesta promedio del cliente: 4-24 horas
- Disponibilidad: segun uptime de la plataforma

## Algoritmo de Seleccion
```
1. SI urgencia == EMERGENCY → Telegram + Email (ambos)
2. SI tiene_adjuntos_grandes → Plataforma
3. SI tipo == "entregable_formal" → Email
4. SI urgencia == HIGH y sin_adjuntos → Telegram
5. SI longitud > 2000 caracteres → Email o Plataforma
6. SI cliente_respondio_mas_rapido_en(canal) → ese canal
7. SI canal_preferido_del_cliente existe → ese canal
8. DEFAULT → Email
```

## Adaptacion de Formato
Cada canal tiene restricciones de formato. Al seleccionar canal, adaptar:
- Telegram: Markdown simplificado, emojis como indicadores, links cortos
- Email: HTML con headers, formato profesional, firma
- Plataforma: formato nativo de la plataforma, menciones, labels

## Reglas
1. Nunca enviar informacion sensible por canal no encriptado
2. Si el canal primario falla, intentar fallback antes de encolar
3. Para EMERGENCY, enviar por TODOS los canales disponibles
4. Registrar canal usado y resultado para mejorar seleccion futura
5. Si el cliente respondio pidiendo cambio de canal, respetar para futuro
6. Revisar salud de canales cada 5 minutos

## Metricas de Canal
- Response rate por canal (% de mensajes con respuesta)
- Tiempo promedio de respuesta por canal
- Tasa de entrega exitosa por canal
- Preferencia implicita del cliente (donde responde mas rapido)
