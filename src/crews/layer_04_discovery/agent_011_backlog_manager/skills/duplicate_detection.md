# Skill: Duplicate Detection

## Descripcion
Deteccion de historias de usuario duplicadas o solapadas usando busqueda
vectorial y analisis semantico. Identifica no solo duplicados exactos
sino tambien historias con diferente redaccion pero mismo intent funcional.

## Responsabilidades
- Generar embeddings de cada historia nueva
- Comparar contra el backlog existente usando similaridad coseno
- Clasificar matches en: duplicado, solapamiento o relacionado
- Tomar accion automatica para duplicados claros
- Reportar solapamientos para decision humana

## Algoritmo de Deteccion

### Fase 1: Preparacion del Embedding
Para cada historia, generar embedding combinando:
- Titulo (peso 0.3)
- Descripcion completa (peso 0.4)
- Acceptance Criteria concatenados (peso 0.3)

### Fase 2: Busqueda Vectorial
```
query = embed(titulo + descripcion + ACs)
results = vector_search(query, collection="backlog", top_k=10)
```

### Fase 3: Clasificacion de Matches
| Score de Similaridad | Clasificacion | Accion                          |
|----------------------|---------------|---------------------------------|
| > 0.95               | DUPLICATE     | Marcar nueva como duplicada     |
| 0.85 - 0.95          | OVERLAP       | Reportar al PO para decision    |
| 0.80 - 0.85          | RELATED       | Crear vinculo bidireccional     |
| < 0.80               | UNIQUE        | No hay duplicado                |

### Fase 4: Validacion Manual
Para scores entre 0.85 y 0.95, generar reporte detallado:
```json
{
  "story_a": "US-042: Login con Google",
  "story_b": "US-067: Autenticacion via OAuth providers",
  "similarity_score": 0.91,
  "overlap_analysis": "Ambas historias cubren autenticacion OAuth. US-042 es especifica a Google, US-067 es generica para multiples providers.",
  "recommendation": "MERGE: US-067 como historia padre, US-042 como sub-task"
}
```

## Reglas
1. Nunca eliminar una historia automaticamente — solo marcar como duplicada
2. La historia original (menor ID) siempre tiene precedencia
3. Si hay duda, clasificar como OVERLAP (requiere decision humana)
4. Ejecutar deteccion en cada historia nueva (tiempo real)
5. Ejecutar scan batch semanal sobre todo el backlog
6. Historias en estado "done" tambien se incluyen en la comparacion
7. Considerar ACs como factor diferenciador: misma descripcion con ACs distintos NO es duplicado

## Deteccion Batch
Ademas de la deteccion en tiempo real, ejecutar periodicamente:
```
1. Tomar todas las historias activas (status != done, rejected, duplicate)
2. Comparar cada par unico (N*(N-1)/2 comparaciones)
3. Optimizar con clustering: agrupar por modulo primero
4. Generar reporte de duplicados/solapamientos nuevos
5. Publicar al PM y PO para revision
```

## Falsos Positivos
Para reducir falsos positivos:
- Si las historias pertenecen a modulos diferentes, reducir score en 0.10
- Si los ACs son completamente distintos, reducir score en 0.15
- Si los roles son diferentes, reducir score en 0.05
- Si ya fueron revisadas y marcadas como "not_duplicate", excluir del par

## Metricas
- Duplicados detectados por sprint
- Tasa de falsos positivos (marcados como duplicado pero no lo eran)
- Tasa de falsos negativos (duplicados que llegaron a implementacion)
- Tiempo promedio de deteccion
- Ahorro estimado (historias duplicadas que no se implementaron dos veces)
