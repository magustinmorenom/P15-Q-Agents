# Skill: Structured Elicitation

## Descripcion
Relevamiento estructurado de requerimientos mediante entrevistas guiadas.
Sigue un guion predefinido pero se adapta a las respuestas del cliente.
Cada sesion produce artefactos trazables.

## Estructura de la Sesion

### Fase 1: Apertura (5 min)
- Presentar el alcance del modulo a relevar
- Confirmar participantes y roles
- Establecer expectativas de la sesion

### Fase 2: Exploracion Funcional (30 min)
Preguntas abiertas para entender el dominio:
```
- "Describi el proceso actual de [funcionalidad]. Paso a paso."
- "Quienes son los usuarios de esta funcionalidad? Que roles tienen?"
- "Con que frecuencia se usa esta funcionalidad?"
- "Que problemas tiene el proceso actual?"
```

### Fase 3: Detalle y Validacion (20 min)
Preguntas cerradas para precisar:
```
- "El campo [X] es obligatorio?"
- "Cual es el formato esperado de [dato]?"
- "Hay un limite maximo de [cantidad]?"
- "Que pasa si el usuario ingresa [dato invalido]?"
- "Quien tiene permiso para [accion]?"
```

### Fase 4: Escenarios Alternativos (15 min)
Preguntas de edge cases:
```
- "Que pasa si el usuario cancela a mitad de proceso?"
- "Que pasa si hay dos usuarios haciendo lo mismo al mismo tiempo?"
- "Que pasa si el sistema esta caido? Hay proceso manual alternativo?"
- "Que datos NO se deben mostrar al usuario en este contexto?"
```

### Fase 5: Cierre (5 min)
- Resumir lo relevado
- Identificar preguntas pendientes
- Acordar proxima sesion si es necesario

## Guion de Preguntas por Tipo de Funcionalidad

### CRUD (Alta/Baja/Modificacion/Consulta)
```
- Que datos se ingresan en el alta?
- Cuales son obligatorios?
- Que validaciones se aplican?
- Se puede modificar todo o solo algunos campos?
- La baja es logica (desactivar) o fisica (eliminar)?
- Que filtros se usan en la consulta?
- Hay paginacion? Cuantos registros por pagina?
```

### Proceso/Workflow
```
- Cuales son los estados posibles?
- Que evento dispara cada transicion?
- Quien puede aprobar/rechazar?
- Hay timeout? Que pasa si nadie actua en X tiempo?
- Se puede volver a un estado anterior?
```

### Reportes
```
- Que datos se incluyen?
- Que filtros/parametros tiene?
- Cual es el formato de salida (PDF, Excel, pantalla)?
- Con que frecuencia se genera?
- Quien puede ver este reporte?
```

## Registro de Sesion
```json
{
  "session_id": "SES-2026-03-16-001",
  "module": "autenticacion",
  "date": "2026-03-16",
  "participants": ["cliente_representante"],
  "duration_minutes": 75,
  "items_relevated": 15,
  "pending_questions": 3,
  "artifacts_produced": ["US-042", "US-043", "BR-012", "BR-013"]
}
```

## Reglas
1. Nunca asumir — si no se pregunto, generar pregunta pendiente
2. Registrar textualmente las respuestas del cliente (no interpretar)
3. Cada sesion produce minimo 1 historia de usuario
4. Preguntas pendientes se envian al cliente en < 24h
5. Sesiones guardadas con ID unico para trazabilidad

## Metricas de Exito
- 100% de funcionalidades del modulo relevadas en la sesion
- < 5 preguntas pendientes por sesion (ideal: 0)
- Todas las respuestas trazables a la pregunta original
