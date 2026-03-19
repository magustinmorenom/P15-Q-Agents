# Skill: Team Lifecycle

## Descripcion
Gestion del ciclo de vida completo de equipos de modulo. Un equipo de modulo
es un grupo temporal de agentes coordinados para trabajar en un bounded context
o modulo de negocio especifico, con comunicacion dedicada y liderazgo definido.

## Responsabilidades
- Evaluar cuando crear un equipo nuevo (criterios de activacion)
- Seleccionar agentes para el equipo segun skills necesarios
- Designar lider del equipo (agente con mas contexto del modulo)
- Crear canal de comunicacion dedicado en el message bus
- Monitorear performance del equipo (velocity, completion rate)
- Disolver el equipo cuando se cumplen criterios de finalizacion

## Ciclo de Vida del Equipo
```
PROPOSAL -> FORMATION -> ACTIVE -> WINDING_DOWN -> DISSOLVED

PROPOSAL: Se detecta necesidad de equipo (> 5 tareas activas en modulo)
FORMATION: Se seleccionan agentes, se asigna lider, se crea canal
ACTIVE: Equipo trabajando, tareas fluyendo, metricas activas
WINDING_DOWN: Ultimas tareas en progreso, no se asignan nuevas
DISSOLVED: Agentes liberados, canal archivado, metricas guardadas
```

## Criterios de Creacion
1. Modulo con mas de 5 tareas activas simultaneas
2. PO marca modulo como "critico" o "fast-track"
3. Tareas del modulo requieren coordinacion entre 3+ layers
4. Tasa de errores del modulo > 15% (necesita focus team)

## Criterios de Disolucion
1. Todas las tareas del modulo completadas y validadas
2. Modulo despriorizado por el PO (quedan < 2 tareas)
3. Agentes del equipo necesarios urgentemente en otro modulo
4. Equipo activo > 10 dias sin completar tareas (stall)

## Estructura del Equipo
```json
{
  "team_id": "TEAM-auth-module",
  "module": "autenticacion",
  "status": "ACTIVE",
  "created_at": "2026-03-15T10:00:00Z",
  "leader": "agent_006",
  "members": ["agent_006", "agent_008", "agent_016", "agent_017", "agent_019"],
  "channel": "team_auth_module",
  "tasks_total": 12,
  "tasks_completed": 7,
  "velocity": 3.5
}
```

## Reglas
1. Un agente puede pertenecer a maximo 2 equipos simultaneamente
2. El lider del equipo debe ser del layer mas cercano al trabajo principal
3. Los equipos criticos tienen prioridad en asignacion de agentes
4. Mantener registro historico de equipos disueltos para aprendizaje
5. Notificar a Mission Control cada cambio de estado del equipo

## Metricas de Exito
- Equipos formados en < 60 segundos desde la deteccion de necesidad
- Velocity del equipo > velocity individual de sus miembros
- Tasa de disolucion limpia (sin tareas pendientes) > 95%
