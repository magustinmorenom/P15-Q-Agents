# Skill: Query Optimization

## Descripcion
Analisis y optimizacion de queries SQL lentas o ineficientes. Usa EXPLAIN ANALYZE
para diagnosticar problemas de performance, propone indices, reescrituras y
estrategias de caching para reducir tiempos de respuesta.

## Responsabilidades
- Analizar queries lentas identificadas por slow query log o APM
- Ejecutar EXPLAIN ANALYZE para obtener planes de ejecucion
- Identificar anti-patterns: sequential scans, nested loops, cartesian products
- Proponer indices optimos evaluando impacto en reads y writes
- Reescribir queries ineficientes preservando semantica
- Recomendar materialized views o particionamiento cuando aplique

## Input
- Query SQL problematica con contexto de uso
- Schema de tablas involucradas
- Volumetria de tablas
- Indices existentes
- Frecuencia de ejecucion de la query

Formato esperado:
```yaml
slow_query:
  sql: "SELECT o.*, c.name FROM orders o JOIN customers c ON o.customer_id = c.id WHERE o.status = 'pending' AND o.created_at > '2026-01-01' ORDER BY o.created_at DESC LIMIT 50"
  avg_execution_time_ms: 1200
  frequency: "200/hour"
  tables:
    orders: { rows: 2000000, indices: [pk, idx_status] }
    customers: { rows: 50000, indices: [pk] }
```

## Output
Reporte de optimizacion:
```
QUERY OPTIMIZATION REPORT
=========================
Query ID: QRY-2026-0042
Original Time: 1200ms avg
Optimized Time: 15ms avg (98.75% improvement)

EXPLAIN ANALYZE (before):
  Seq Scan on orders (cost=0.00..85000.00 rows=15000)
    Filter: (status = 'pending' AND created_at > '2026-01-01')
    Rows Removed by Filter: 1985000

PROBLEMS DETECTED:
  1. [CRITICAL] Sequential scan on orders (2M rows) - missing composite index
  2. [WARNING] Sort operation on disk (work_mem insufficient for dataset)

OPTIMIZATIONS:
  1. Create composite index:
     CREATE INDEX idx_orders_status_created ON orders(status, created_at DESC)
       WHERE deleted_at IS NULL;
     Impact: reads -98%, writes +2ms per INSERT

  2. Rewrite with covering index (index-only scan):
     CREATE INDEX idx_orders_covering ON orders(status, created_at DESC)
       INCLUDE (customer_id) WHERE deleted_at IS NULL;

EXPLAIN ANALYZE (after):
  Index Scan using idx_orders_covering (cost=0.43..125.00 rows=50)
```

## Reglas
1. Siempre ejecutar EXPLAIN ANALYZE, nunca EXPLAIN solo (necesitamos tiempos reales)
2. No crear indice sin evaluar impacto en writes (mas indices = inserts mas lentos)
3. Preferir indices parciales (WHERE deleted_at IS NULL) para excluir soft deletes
4. Preferir indices compuestos sobre multiples indices simples
5. Orden de columnas en indice compuesto: igualdad primero, rango despues
6. Considerar covering index (INCLUDE) para evitar heap lookups
7. No recomendar indice si la tabla tiene <10K rows (seq scan es aceptable)
8. Documentar trade-off read vs write para cada indice propuesto
9. Si la mejora es <20%, evaluar si el indice se justifica
10. Queries ejecutadas <10 veces/hora raramente justifican indice dedicado

## Anti-Patterns Comunes
- **N+1 queries**: Detectar loops que ejecutan query por cada row
- **SELECT ***: Reemplazar por columnas especificas
- **OR en WHERE**: Evaluar si UNION ALL es mas eficiente
- **NOT IN subquery**: Reemplazar por LEFT JOIN ... IS NULL
- **LIKE '%texto%'**: Recomendar full-text search o trigram index
- **DISTINCT innecesario**: Indica join mal formulado

## Ejemplo de Uso
```
1. Recibir query problematica via message_bus
2. Ejecutar EXPLAIN ANALYZE en database_query
3. Analizar plan de ejecucion
4. Identificar bottlenecks
5. Proponer optimizaciones
6. Ejecutar EXPLAIN ANALYZE con indice propuesto
7. Documentar before/after
8. Publicar recomendacion via message_bus
```
