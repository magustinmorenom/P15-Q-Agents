# Skill: Interview Transcription

## Descripcion
Registro fiel de las sesiones de relevamiento con el cliente. Cada respuesta
se transcribe textualmente, se categoriza, y se marca para seguimiento
posterior. La transcripcion es la fuente primaria de verdad del relevamiento.

## Estructura de Transcripcion
```markdown
# Sesion de Relevamiento: SES-YYYY-MM-DD-NNN

## Informacion General
- Fecha: YYYY-MM-DD
- Hora: HH:MM - HH:MM
- Modulo: [nombre_modulo]
- Participantes:
  - Cliente: [nombre/rol]
  - Analista: agent_008 (Functional Analyst)
  - Observadores: [otros agentes presentes]

## Transcripcion

### Bloque 1: [Tema/Funcionalidad]

**P1** (Pregunta abierta):
"Describi como funciona actualmente el proceso de [X]"

**R1** (Respuesta del cliente):
"[Transcripcion textual de la respuesta del cliente]"

**Clasificacion**: FUNCIONAL | REGLA_NEGOCIO | DATO | RESTRICCION
**Artefactos generados**: US-042, BR-012
**Seguimiento**: Ninguno

---

**P2** (Pregunta cerrada):
"El campo email es obligatorio?"

**R2** (Respuesta):
"Si, siempre obligatorio. Y debe ser unico en el sistema."

**Clasificacion**: DATO | RESTRICCION
**Artefactos generados**: BR-013
**Seguimiento**: Verificar unicidad a nivel de DB

---

**P3** (Pregunta de edge case):
"Que pasa si el usuario ingresa un email que ya existe?"

**R3** (Respuesta):
"Mostrar un error. No revelar si el email esta registrado por seguridad."

**Clasificacion**: REGLA_NEGOCIO | SEGURIDAD
**Artefactos generados**: BR-014
**Seguimiento**: Validar con Security (agent_023)
```

## Clasificacion de Respuestas
- **FUNCIONAL**: Describe una funcionalidad o comportamiento del sistema
- **REGLA_NEGOCIO**: Define una regla que el sistema debe cumplir
- **DATO**: Describe un campo, formato, o estructura de datos
- **RESTRICCION**: Limite, condicion, o constraint del sistema
- **SEGURIDAD**: Requerimiento de seguridad o privacidad
- **UX**: Preferencia de interfaz o experiencia de usuario
- **FUERA_ALCANCE**: Tema mencionado pero fuera del modulo actual

## Items Pendientes
Al final de cada transcripcion, listar:
```markdown
## Items Pendientes
| ID   | Pregunta                                    | Prioridad | Deadline   |
|------|---------------------------------------------|-----------|------------|
| PND-1| Cuantos intentos fallidos antes de bloquear? | Alta      | 2026-03-18 |
| PND-2| Se permite login con Google/SSO?             | Media     | 2026-03-20 |
```

## Resumen de la Sesion
```markdown
## Resumen
- Funcionalidades relevadas: 5
- Historias generadas: 3 (US-042, US-043, US-044)
- Reglas de negocio: 4 (BR-012 a BR-015)
- Preguntas pendientes: 2
- Proxima sesion: [fecha] o "No requerida"
```

## Reglas
1. NUNCA parafrasear respuestas del cliente — transcribir textualmente
2. NUNCA asumir lo que el cliente quiso decir — si es ambiguo, preguntar
3. Toda respuesta debe tener clasificacion
4. Items pendientes deben tener deadline
5. Cada sesion genera al menos el resumen al final

## Metricas de Exito
- 100% de respuestas transcriptas con clasificacion
- Items pendientes enviados al cliente en < 24h
- Trazabilidad completa: sesion -> pregunta -> respuesta -> artefacto
