# Skill: Story Normalization

## Descripcion
Normalizacion de historias de usuario al formato estandar de la fabrica.
Toda historia que ingresa al backlog debe pasar por este proceso para
garantizar consistencia, completitud y trazabilidad.

## Formato Estandar
Toda historia DEBE seguir la estructura:
```
Como [rol del usuario],
quiero [accion que desea realizar],
para [beneficio o valor que obtiene].
```

## Proceso de Normalizacion

### Paso 1: Validar Estructura
- Verificar presencia de los 3 componentes: rol, accion, beneficio
- Si falta el rol: inferir del contexto del modulo o marcar para revision
- Si falta el beneficio: generar borrador basado en la accion y el UC vinculado
- Si la historia es una frase libre, reestructurar al formato estandar

### Paso 2: Asignar ID
- Consultar ultimo ID asignado en el backlog
- Asignar US-NNN con el siguiente numero secuencial
- Nunca reutilizar un ID, incluso si la historia fue eliminada

### Paso 3: Extraer Acceptance Criteria
- Buscar ACs explicitos en el texto original
- Formato obligatorio: Given-When-Then
- Minimo 2 ACs por historia; si hay menos, generar borradores
- Cada AC debe ser testeable (sin ambiguedad)

### Paso 4: Vincular con Artefactos
- Buscar BR-NNN mencionadas explicitamente en el texto
- Usar vector_search para encontrar BRs semanticamente relacionadas
- Buscar UC-NNN que justifican la existencia de esta historia
- Crear vinculos bidireccionales

### Paso 5: Clasificar y Etiquetar
- Modulo: auth, dashboard, payments, etc. (segun arquitectura)
- Tipo: feature, bugfix, tech-debt, improvement
- Complejidad: XS, S, M, L, XL (estimacion preliminar)

## Reglas de Normalizacion
1. No cambiar la intencion original de la historia
2. Preservar todo contexto del autor original en notas
3. Si la historia es demasiado grande (>5 ACs), sugerir split
4. Si la historia es demasiado vaga, marcar como "needs_clarification"
5. Historias tecnicas (tech-debt) pueden omitir el formato "Como..."
   pero DEBEN tener ACs y justificacion
6. No inventar ACs que no se deriven del texto o de los BR/UC vinculados
7. Siempre incluir el AC negativo (que pasa cuando falla)

## Ejemplos

### Historia Original (mal formateada)
```
"El usuario deberia poder exportar datos a CSV"
```

### Historia Normalizada
```yaml
id: US-043
title: "Exportar datos a CSV"
description: >
  Como usuario del dashboard,
  quiero exportar los datos visualizados a formato CSV,
  para poder analizarlos en herramientas externas como Excel.
acceptance_criteria:
  - given: "El usuario esta viendo datos en el dashboard"
    when: "Hace click en el boton 'Exportar CSV'"
    then: "Se descarga un archivo .csv con todos los datos visibles"
  - given: "El usuario tiene filtros activos en el dashboard"
    when: "Exporta a CSV"
    then: "El archivo contiene solo los datos filtrados"
  - given: "No hay datos para mostrar"
    when: "El usuario intenta exportar"
    then: "Se muestra mensaje 'No hay datos para exportar'"
notes: "Historia original del Functional Analyst, normalizada por Backlog Manager"
```

## Metricas
- Historias normalizadas por sprint
- Tasa de historias que requieren re-normalizacion
- Tiempo promedio de normalizacion
- Historias rechazadas en review post-normalizacion
