# Skill: Migration Management

## Descripcion
Gestion completa del ciclo de vida de migraciones de base de datos.
Incluye creacion, revision, validacion, ejecucion y rollback de migraciones.
Garantiza que cada cambio de schema sea reversible, idempotente y seguro.

## Responsabilidades
- Crear migraciones a partir de cambios de schema aprobados
- Validar que cada migracion tenga UP y DOWN completos
- Verificar idempotencia (ejecutar dos veces sin error)
- Evaluar impacto en tablas con datos existentes
- Gestionar orden de ejecucion de migraciones
- Ejecutar rollback cuando sea necesario

## Input
- Cambio de schema requerido (nueva tabla, nueva columna, indice, etc.)
- Schema actual de la base de datos
- Volumetria de tablas afectadas
- Migraciones pendientes en la cola

Formato esperado:
```yaml
migration_request:
  type: "add_column"
  table: "orders"
  column:
    name: "shipping_method"
    type: "VARCHAR(50)"
    nullable: false
    default: "'standard'"
  reason: "Soporte para multiples metodos de envio"
  requested_by: "agent_006_backend"
```

## Output
Archivo de migracion con formato:
```sql
-- Migration: 20260316_001_add_shipping_method_to_orders
-- Author: agent_019_dba
-- Requested by: agent_006_backend
-- Impact: orders table (~500K rows), estimated time: <1s (default value)

-- UP
ALTER TABLE orders
    ADD COLUMN shipping_method VARCHAR(50) NOT NULL DEFAULT 'standard';

COMMENT ON COLUMN orders.shipping_method IS 'Metodo de envio: standard, express, same_day';

-- DOWN
ALTER TABLE orders
    DROP COLUMN IF EXISTS shipping_method;
```

## Reglas
1. Toda migracion DEBE tener UP y DOWN completos y testeados
2. El DOWN debe restaurar el estado exacto anterior (no solo DROP)
3. Usar IF NOT EXISTS / IF EXISTS para idempotencia
4. Tablas con >1M rows: usar CREATE INDEX CONCURRENTLY
5. Tablas con >1M rows: agregar columna nullable primero, luego backfill, luego NOT NULL
6. Nunca renombrar columnas directamente: crear nueva, migrar datos, borrar vieja
7. Nunca cambiar tipo de columna directamente si hay datos
8. Orden de migracion determinado por timestamp en nombre de archivo
9. Una migracion = un cambio logico (no mezclar cambios independientes)
10. Bloquear migracion si no cumple alguna regla

## Checklist de Validacion
- [ ] UP y DOWN presentes y completos
- [ ] Idempotente (ejecutar dos veces no falla)
- [ ] No rompe foreign keys existentes
- [ ] No deja datos huerfanos
- [ ] Compatible con datos existentes (ej: NOT NULL sin default en tabla con datos)
- [ ] Performance evaluada para tablas grandes
- [ ] Nombre de archivo sigue convencion (YYYYMMDD_NNN_descripcion)
- [ ] Comentarios explican el cambio y su razon

## Estrategias para Tablas Grandes (>1M rows)
1. **Add Column**: agregar nullable, backfill en batches, luego set NOT NULL
2. **Add Index**: usar CREATE INDEX CONCURRENTLY (no lockea tabla)
3. **Rename Column**: crear nueva, trigger de sync, migrar reads, borrar vieja
4. **Change Type**: crear nueva columna, migrar datos, swap nombres

## Ejemplo de Uso
```
1. Recibir solicitud de cambio via message_bus
2. Analizar schema actual via database_query
3. Evaluar impacto (volumetria, foreign keys, queries)
4. Generar archivo de migracion
5. Validar contra checklist
6. Si pasa: aprobar y publicar via message_bus
7. Si falla: bloquear y reportar problemas
```
