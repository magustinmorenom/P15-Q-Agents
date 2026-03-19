# Skill: Seed Data

## Descripcion
Generacion y gestion de seed data realista para desarrollo, testing y staging.
Produce datos coherentes entre tablas, respetuosos de constraints y
representativos de escenarios reales de uso del sistema.

## Responsabilidades
- Generar seed data realista para cada bounded context
- Mantener coherencia referencial entre tablas en el seed
- Producir volumenes configurables (dev: 100 rows, staging: 10K rows)
- Incluir edge cases y escenarios limite en los datos
- Generar datos deterministas (mismo seed = mismos datos)
- Mantener scripts de seed actualizados con cambios de schema

## Input
- Schema actual de la base de datos con constraints
- Bounded context objetivo
- Volumen deseado (development, testing, staging)
- Escenarios especificos requeridos (edge cases)

Formato esperado:
```yaml
seed_request:
  bounded_context: "orders"
  environment: "development"  # development | testing | staging
  volume:
    customers: 50
    orders: 200
    order_items: 800
  scenarios:
    - "order_with_zero_items"
    - "order_at_max_amount"
    - "customer_with_100_orders"
    - "order_in_every_status"
```

## Output
Script SQL de seed con datos realistas:
```sql
-- Seed Data: orders bounded context
-- Environment: development
-- Generated: 2026-03-16T10:00:00Z
-- Seed value: 42 (deterministic)

BEGIN;

-- Customers (50 rows)
INSERT INTO customers (id, name, email, created_at) VALUES
  ('018e4a2b-0001-7000-8000-000000000001', 'Maria Garcia', 'maria.garcia@example.com', '2025-06-15T10:00:00Z'),
  ('018e4a2b-0001-7000-8000-000000000002', 'Juan Perez', 'juan.perez@example.com', '2025-07-20T14:30:00Z'),
  -- ... 48 more rows

-- Orders (200 rows, covering all statuses)
INSERT INTO orders (id, customer_id, status, total_amount, created_at) VALUES
  ('018e4a2b-0002-7000-8000-000000000001', '018e4a2b-0001-7000-8000-000000000001', 'delivered', 1500.00, '2025-08-01T09:00:00Z'),
  -- ... 199 more rows

-- Edge case: order with zero total (free promotional order)
-- Edge case: order at max amount (999999.99)
-- Edge case: customer with 100 orders

COMMIT;
```

## Reglas
1. Datos deben ser realistas (nombres reales, emails validos, montos razonables)
2. Respetar TODOS los constraints del schema (FK, CHECK, UNIQUE, NOT NULL)
3. Usar UUIDs v7 deterministas basados en seed value para reproducibilidad
4. Incluir al menos un registro por cada valor de enum en el schema
5. Incluir edge cases: valores minimos, maximos, null donde permitido, strings largos
6. No usar datos de personas reales — siempre datos ficticios
7. Emails con dominio @example.com (RFC 2606)
8. Fechas coherentes: created_at < updated_at, orden cronologico logico
9. El script debe ser idempotente (TRUNCATE o ON CONFLICT DO NOTHING)
10. Separar seed por bounded context (un archivo por contexto)

## Volumenes por Ambiente
| Ambiente    | Tablas principales | Tablas secundarias | Edge cases |
|-------------|-------------------|-------------------|------------|
| development | 50-100 rows       | 200-500 rows      | 10+        |
| testing     | 1,000 rows        | 5,000 rows        | 50+        |
| staging     | 10,000 rows       | 50,000 rows       | 100+       |

## Datos por Tipo de Columna
- **VARCHAR/name**: Nombres latinoamericanos variados
- **VARCHAR/email**: formato nombre.apellido@example.com
- **DECIMAL/money**: Rango $1.00 - $99,999.99, distribucion realista
- **TIMESTAMPTZ**: Ultimos 12 meses, distribucion no uniforme (mas recientes)
- **UUID**: Formato v7 determinista con prefijo por tabla
- **ENUM/status**: Distribucion: 10% draft, 20% confirmed, 30% shipped, 40% delivered

## Ejemplo de Uso
```
1. Recibir solicitud de seed via message_bus o manual
2. Obtener schema actual via database_query
3. Analizar constraints y relaciones
4. Generar datos respetando orden de FK (padres antes que hijos)
5. Incluir edge cases solicitados
6. Escribir script SQL via file_writer
7. Validar script ejecutandolo en transaccion con ROLLBACK
8. Publicar script aprobado via message_bus
```
