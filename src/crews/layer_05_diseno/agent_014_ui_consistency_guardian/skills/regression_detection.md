# Skill: Regression Detection

## Descripcion
Deteccion de regresiones visuales comparando el estado actual de diseno
y codigo contra la baseline aprobada. Identifica cambios no intencionales,
features eliminadas, y modificaciones sin justificacion.

## Responsabilidades
- Comparar estado actual vs baseline aprobada
- Clasificar diferencias por tipo y severidad
- Emitir bloqueos cuando se detectan regresiones
- Registrar cambios aprobados para futuras comparaciones
- Notificar a los agentes responsables

## Tipos de Diferencia

### REGRESSION (Severidad: CRITICAL)
Cambio no intencional que rompe algo que funcionaba.
- Un token cambio de valor sin actualizacion del design system
- Un componente perdio un estado (ej: hover ya no funciona)
- Layout se descuadro en algun breakpoint
- Accion: BLOQUEAR hasta correccion

### REMOVAL (Severidad: HIGH)
Feature aprobada que desaparecio sin justificacion.
- Un boton que estaba en la spec ya no esta
- Un campo de formulario eliminado
- Una pantalla completa que desaparecio
- Accion: BLOQUEAR hasta justificacion del PO o restauracion

### MODIFICATION (Severidad: MEDIUM)
Cambio intencional sin aprobacion registrada.
- Un color cambio de shade
- Un espaciado aumento o disminuyo
- Una animacion fue modificada
- Accion: Buscar justificacion → si existe, registrar y aprobar; si no, BLOQUEAR

### ADDITION (Severidad: INFO)
Elemento nuevo que no estaba en la baseline.
- Nuevo componente que corresponde a spec nueva
- Nueva pantalla que corresponde a wireframe nuevo
- Accion: Verificar que tiene spec correspondiente → si si, OK; si no, WARNING

## Algoritmo de Comparacion
```
Para cada componente en baseline:
  1. Buscar componente equivalente en estado actual
  2. Si no existe → REMOVAL
  3. Si existe, comparar propiedades:
     Para cada propiedad en baseline:
       Si valor_actual != valor_baseline:
         Si hay justificacion registrada → APPROVED_CHANGE
         Si no hay justificacion → REGRESSION o MODIFICATION
  4. Buscar elementos en actual que no estan en baseline → ADDITION
```

## Propiedades Comparadas
- Tokens de color (background, text, border)
- Tokens de tipografia (family, size, weight)
- Tokens de espaciado (padding, margin, gap)
- Tokens de forma (borderRadius, shadow)
- Estructura de layout (grid, flex, areas)
- Elementos presentes (botones, inputs, labels)
- Estados de componentes (default, hover, focus, disabled)
- Contenido de texto (labels, placeholders)

## Reglas
1. Nunca dejar pasar una REGRESSION sin bloqueo
2. REMOVALS siempre requieren justificacion explicita del PO
3. Si hay duda, clasificar como REGRESSION (false positive > false negative)
4. Bloqueos se comunican via message bus a todos los agentes afectados
5. Solo el PO o el CTO pueden desbloquear una REGRESSION
6. Mantener log de todas las comparaciones para auditorias
7. Ejecutar deteccion despues de cada delivery del UI Agent o Code Generator

## Formato de Bloqueo
```json
{
  "block_id": "BLK-2026-0316-001",
  "type": "REGRESSION",
  "severity": "CRITICAL",
  "component": "CS-042 Button",
  "property": "hover.background",
  "expected": "color.primary.700",
  "actual": "color.primary.500",
  "detected_at": "2026-03-16T14:30:00Z",
  "blocked_agent": "code_generator",
  "resolution": "pending",
  "unblock_requires": "Fix or PO approval"
}
```
