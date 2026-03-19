# Skill: Question Generation

## Descripcion
Generacion de preguntas precisas y accionables para resolver gaps
detectados en los requerimientos. Cada pregunta esta disenada para
obtener la informacion faltante de forma directa y sin ambiguedad.

## Tipos de Preguntas

### 1. Preguntas de Clarificacion
Resuelven ambiguedades en texto existente.
```
Gap: "El sistema debe responder rapido"
Pregunta: "Cual es el tiempo de respuesta maximo aceptable?
          Opciones: a) < 200ms  b) < 500ms  c) < 1 segundo  d) otro"
```

### 2. Preguntas de Completitud
Obtienen informacion faltante.
```
Gap: No se especifican los campos del formulario
Pregunta: "Para el formulario de registro, necesito saber:
          1. Lista completa de campos
          2. Cuales son obligatorios
          3. Formato o validacion de cada campo
          4. Hay campos con valores predeterminados?"
```

### 3. Preguntas de Edge Case
Cubren escenarios atipicos.
```
Gap: No se documenta que pasa con input invalido
Pregunta: "Si el usuario ingresa un email con formato invalido:
          a) Se muestra error inline inmediato?
          b) Se muestra error al enviar el formulario?
          c) Se auto-corrige (ej: quitar espacios)?
          Que mensaje de error debe mostrar?"
```

### 4. Preguntas de Conflicto
Resuelven contradicciones entre artefactos.
```
Gap: US-042 dice "max 3 intentos" pero BR-012 dice "max 5"
Pregunta: "Hay una contradiccion entre US-042 y BR-012 sobre el
          numero maximo de intentos de login.
          Cual es el valor correcto: 3 o 5 intentos?
          El valor es el mismo para todos los tipos de usuario?"
```

### 5. Preguntas de Confirmacion
Validan supuestos implicitos.
```
Gap: La historia asume que el usuario ya esta registrado
Pregunta: "Para confirmar: la funcionalidad de login solo esta
          disponible para usuarios ya registrados? No hay opcion
          de 'crear cuenta' desde la pantalla de login?"
```

## Estructura de una Buena Pregunta
```markdown
## Pregunta Q-NNN

**Contexto**: [Donde se detecto el gap]
**Gap**: [Que informacion falta]
**Pregunta**: [La pregunta en si, clara y directa]
**Opciones** (si aplica): [Opciones predefinidas para facilitar respuesta]
**Impacto**: [Que se bloquea si no se resuelve]
**Prioridad**: [CRITICA | ALTA | MEDIA | BAJA]
**Deadline sugerido**: [Fecha]
```

## Reglas de Calidad
1. **Una pregunta = un tema**: No combinar preguntas sobre temas diferentes
2. **Opciones cuando sea posible**: Facilitar la respuesta del cliente
3. **Contexto incluido**: El cliente debe entender sin leer todo el artefacto
4. **Impacto claro**: El cliente sabe por que es importante responder
5. **No preguntar lo que ya se sabe**: Verificar contra contexto existente

## Anti-Patrones
- "Como deberia funcionar esto?" (demasiado abierto)
- "Esta bien asi?" (sugiere respuesta)
- "Podrias explicar mejor?" (no dice que explicar)
- Pregunta compuesta con 5 sub-preguntas (dividir en 5 preguntas separadas)

## Ejemplo Completo
```markdown
## Pregunta Q-008

**Contexto**: Revisando US-042 (Login con 2FA) y sus edge cases
**Gap**: No se documenta el flujo de recuperacion cuando el usuario
pierde acceso a su dispositivo de 2FA
**Pregunta**: Si un usuario pierde su celular (donde tiene la app de 2FA)
y no puede generar codigos, como recupera acceso a su cuenta?
**Opciones**:
  a) Codigos de recuperacion generados al activar 2FA (8 codigos de un uso)
  b) Verificacion por email con link temporal
  c) Contacto con soporte para verificacion manual de identidad
  d) Otro mecanismo (describir)
**Impacto**: Sin esto, usuarios que pierden su dispositivo quedan bloqueados
permanentemente. Bloquea desarrollo de US-042.
**Prioridad**: CRITICA
**Deadline sugerido**: 2026-03-18
```

## Metricas de Exito
- 100% de gaps tienen al menos 1 pregunta asociada
- Tasa de respuesta del cliente > 90% en plazo
- < 5% de preguntas requieren re-formulacion por ambiguedad
