# Skill: Intervention Protocols

## Descripcion
Protocolos de intervencion directa sobre agentes del sistema. Mission Control
puede pausar agentes, reasignar tareas, reiniciar agentes en error, y escalar
al humano cuando la situacion lo requiere. Cada intervencion queda registrada.

## Responsabilidades
- Ejecutar intervenciones sobre agentes: pause, resume, restart, reassign
- Validar que la intervencion es necesaria y proporcional al problema
- Registrar cada intervencion con motivo, timestamp, y resultado
- Coordinar con el Orchestrator para reasignaciones de tareas
- Escalar al humano cuando la intervencion automatica no es suficiente

## Tipos de Intervencion

### PAUSE (Pausar Agente)
- Cuando: Agente en loop, consumiendo recursos excesivos, o generando output erroneo
- Accion: Publicar evento "pause" al agente via message_bus
- Efecto: Agente deja de procesar tareas, mantiene estado en memoria
- Requiere: Confirmacion automatica (no necesita humano)

### RESUME (Reanudar Agente)
- Cuando: Agente previamente pausado, condicion resuelta
- Accion: Publicar evento "resume" al agente via message_bus
- Efecto: Agente retoma procesamiento desde donde quedo
- Requiere: Verificacion de que la condicion original se resolvio

### RESTART (Reiniciar Agente)
- Cuando: Agente en error irrecuperable, estado corrupto
- Accion: Publicar evento "restart" via message_bus, notificar Orchestrator
- Efecto: Agente se reinicia con estado limpio, tarea actual se re-encola
- Requiere: Notificacion al Orchestrator para re-encolar tarea

### REASSIGN (Reasignar Tarea)
- Cuando: Agente no puede completar tarea (error, timeout, sobrecarga)
- Accion: Notificar al Orchestrator con task_id y motivo
- Efecto: Orchestrator busca otro agente disponible o crea nuevo equipo
- Requiere: Coordinacion con Orchestrator (no es accion unilateral)

### ESCALATE_HUMAN (Escalar a Humano)
- Cuando: Intervencion automatica no resuelve el problema, EMERGENCY
- Accion: Publicar alerta EMERGENCY, enviar notificacion via canales configurados
- Efecto: Humano recibe notificacion con contexto completo del problema
- Requiere: Inclusion de diagnostico, historial de intervenciones previas, y sugerencias

## Protocolo de Decision
```
1. Detectar problema (via monitoring o alertas)
2. Clasificar severidad
3. SI severidad <= WARNING:
     - Registrar, monitorear, esperar resolucion automatica
4. SI severidad == CRITICAL:
     - Intentar PAUSE del agente afectado
     - Notificar Orchestrator para REASSIGN si necesario
     - Si no se resuelve en 180s -> RESTART
5. SI severidad == EMERGENCY:
     - PAUSE de agentes afectados
     - ESCALATE_HUMAN inmediato
     - Orchestrator entra en modo degradado
```

## Registro de Intervenciones
```json
{
  "intervention_id": "INT-2026-03-16-003",
  "timestamp": "2026-03-16T14:35:00Z",
  "type": "RESTART",
  "target_agent": "agent_017",
  "reason": "Error irrecuperable en test suite — 3 reintentos fallidos",
  "triggered_by": "alert ALT-2026-03-16-001",
  "result": "success",
  "duration_seconds": 12,
  "side_effects": ["task TSK-042 re-encolada al Orchestrator"]
}
```

## Reglas de Seguridad
1. Nunca pausar al Orchestrator (agent_002) sin escalar al humano primero
2. Nunca reiniciar mas de 3 agentes simultaneamente (riesgo de cascada)
3. Toda intervencion sobre agentes de Layer 02 (Gobierno) requiere log especial
4. Si una intervencion falla, no reintentar automaticamente — escalar
5. Mantener al menos 1 agente activo por capa critica (L01, L02)

## Metricas de Exito
- Tiempo de respuesta < 10 segundos desde deteccion hasta intervencion
- Tasa de exito de intervenciones automaticas > 85%
- 100% de intervenciones registradas con contexto completo
- 0 intervenciones no autorizadas (fuera de protocolo)
