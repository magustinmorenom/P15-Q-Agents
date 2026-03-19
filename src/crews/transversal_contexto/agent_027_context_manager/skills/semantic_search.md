# Skill: Semantic Search

## Descripcion
Busqueda semantica sobre la base de conocimiento del proyecto usando
embeddings vectoriales. Permite encontrar documentos relevantes por
significado, no solo por keywords exactas.

## Responsabilidades
- Generar y mantener embeddings para todos los documentos
- Ejecutar busquedas semanticas con ranking por relevancia
- Soportar busqueda hibrida (semantica + filtros estructurados)
- Optimizar recall y precision de resultados
- Gestionar indice vectorial (actualizacion, compactacion)

## Tipos de Busqueda

### 1. Semantica Pura
Busca por significado usando similitud coseno entre embeddings:
```
Query: "como manejar errores de autenticacion"
Resultados:
  0.94 - "ADR-008: Error handling strategy for auth module"
  0.89 - "Auth middleware error handling documentation"
  0.82 - "Test cases for authentication failure scenarios"
```

### 2. Filtrada (Structured)
Busca en campos estructurados con filtros exactos:
```
Query: { type: "adr", bounded_context: "auth", status: "accepted" }
Resultados:
  ADR-008: Error handling for auth
  ADR-012: Token refresh strategy
```

### 3. Hibrida
Combina semantica con filtros para precision maxima:
```
Query: {
  text: "error handling patterns",
  filters: { type: "adr", since: "2026-01-01" }
}
Resultados rankeados por:
  score = 0.7 * semantic_score + 0.3 * recency_score
```

## Input
```yaml
search_request:
  query_type: "semantic" | "structured" | "hybrid"
  text: "como se manejan las migraciones de base de datos"
  filters:
    type: "schema" | "adr" | "report" | "code" | "any"
    bounded_context: "orders" | "any"
    author_agent: "agent_019" | "any"
    since: "2026-03-01"  # fecha minima
    status: "active" | "any"
  top_k: 10
  min_relevance: 0.7  # filtrar resultados con score < 0.7
```

## Output
```json
{
  "search_results": {
    "query": "como se manejan las migraciones de base de datos",
    "query_type": "hybrid",
    "total_matches": 15,
    "returned": 10,
    "results": [
      {
        "document_id": "DOC-2026-0030",
        "title": "Migration Management Skill - Agent 019",
        "type": "skill",
        "bounded_context": "shared",
        "relevance_score": 0.96,
        "snippet": "...cada migracion debe tener UP y DOWN completos. El DOWN debe restaurar el estado exacto anterior...",
        "version": "1.2",
        "last_updated": "2026-03-10T10:00:00Z",
        "author": "agent_019_dba"
      }
    ],
    "suggestions": [
      "database schema design",
      "migration rollback procedures"
    ],
    "search_time_ms": 120
  }
}
```

## Configuracion de Embeddings
```yaml
embedding_model: "text-embedding-3-small"
vector_dimensions: 1536
similarity_metric: "cosine"
chunk_size: 500  # tokens per chunk
chunk_overlap: 50  # tokens overlap between chunks
index_type: "hnsw"  # Hierarchical Navigable Small World
ef_construction: 200  # build-time parameter
ef_search: 100  # query-time parameter
```

## Reglas
1. Todo documento nuevo se embede al momento de ingerir
2. Documentos largos se dividen en chunks con overlap
3. Cada chunk mantiene referencia al documento padre
4. Resultados con relevance_score < 0.5 nunca se retornan
5. Busqueda hibrida pondera: 70% semantica + 30% freshness por defecto
6. Top-k maximo: 20 resultados (evitar sobrecarga de contexto)
7. Si <3 resultados con score >0.7: sugerir busquedas alternativas
8. Re-indexar documentos actualizados inmediatamente
9. Compactar indice vectorial semanalmente
10. Monitorear precision de busqueda con feedback de agentes

## Metricas de Calidad
- **Precision@5**: >80% de los top 5 resultados son relevantes
- **Recall@10**: >90% de documentos relevantes aparecen en top 10
- **Search Latency**: P99 < 500ms
- **Index Freshness**: <5 minutos entre ingestion y searchability

## Ejemplo de Uso
```
1. Recibir query de busqueda
2. Si semantica: generar embedding de la query
3. Si hibrida: generar embedding + parsear filtros
4. Ejecutar busqueda en vector_search_tool
5. Si hibrida: aplicar filtros estructurados con database_query
6. Combinar y rankear resultados
7. Filtrar por min_relevance
8. Generar snippets
9. Retornar top-k resultados
```
