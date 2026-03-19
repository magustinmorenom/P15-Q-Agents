# Skill: Performance Patterns

## Descripcion
Patrones de rendimiento aprobados para el sistema. Define como manejar
caching, concurrencia, batch processing, y optimizacion de queries para
asegurar un sistema performante y escalable.

## Patrones Aprobados

### 1. Caching Strategy
```
Nivel 1: In-memory cache (TTL: 60s)
  - Para datos que cambian raramente y se leen frecuentemente
  - Implementar con functools.lru_cache o cachetools
  - Maximo 1000 entries por cache

Nivel 2: Redis cache (TTL: 5-30 min)
  - Para datos compartidos entre agentes
  - Patron: cache-aside (read-through)
  - Invalidacion explicita cuando el dato cambia

Nivel 3: No cache
  - Para datos que cambian frecuentemente
  - Para datos sensibles (tokens, credentials)
  - Para datos de auditoria (siempre frescos)
```

### 2. Async-First Pattern
```python
# CORRECTO: Async por defecto
async def process_task(task_id: str) -> TaskResult:
    result = await agent_registry.get(task_id)
    await message_bus.publish("task_output", result)
    return result

# INCORRECTO: Sync bloqueante
def process_task(task_id: str) -> TaskResult:
    result = agent_registry.get_sync(task_id)  # Bloquea el event loop
    return result
```

### 3. Batch Processing
```
Cuando: Multiples operaciones del mismo tipo
Como: Agrupar en batches de 50-100 items
Ejemplo: Insertar 500 registros -> 5 batches de 100
Beneficio: Reduce round-trips a DB/API
Limite: Batch no mayor a 100 items (memoria)
```

### 4. Connection Pooling
```
PostgreSQL: pool min=5, max=20
Redis: pool min=3, max=10
HTTP clients: connection reuse con httpx.AsyncClient
NUNCA crear conexion por request — siempre pool
```

### 5. Query Optimization
```
Reglas:
- Indices en columnas filtradas frecuentemente
- EXPLAIN ANALYZE para queries > 100ms
- No SELECT * — solo columnas necesarias
- Paginacion obligatoria en list endpoints (max 100 items)
- Evitar N+1 queries: usar JOINs o batch fetch
```

### 6. Event-Driven Decoupling
```
En vez de:  Agent A llama sincronamente a Agent B
Usar:       Agent A publica evento -> Message Bus -> Agent B consume

Beneficios:
- No bloqueo entre agentes
- Retry automatico si Agent B falla
- Trazabilidad de mensajes
```

## Patrones PROHIBIDOS
1. **Polling loops**: No hacer while True + sleep. Usar eventos.
2. **God queries**: No queries con 5+ JOINs. Descomponer.
3. **Sync in async**: No usar sync IO dentro de async functions.
4. **Unbounded results**: No queries sin LIMIT. Siempre paginar.
5. **Cache without TTL**: Todo cache debe tener TTL. No cache eterno.

## Thresholds de Performance
```
API response time:    < 200ms (p95)
Database query:       < 50ms (p95)
Message bus publish:  < 10ms (p95)
Agent task iteration: < 30s por iteracion
Full pipeline:        < 2h por modulo (discovery to deploy)
```

## Reglas
1. Code Generator (agent_016) debe seguir estos patrones al generar codigo
2. Code Review (agent_018) verifica adherencia
3. Drift Audit (agent_022) detecta degradacion de performance
4. Excepciones requieren ADR del CTO

## Metricas de Exito
- P95 API response < 200ms
- 0 queries sin indice en columnas de filtro
- 0 patrones prohibidos en codebase
- Cache hit rate > 80% para datos frecuentes
