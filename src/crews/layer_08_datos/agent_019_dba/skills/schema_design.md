# Skill: Schema Design

## Descripcion
Diseno de schemas de base de datos relacional a partir de modelos de dominio.
Traduce entidades, value objects y agregados en tablas normalizadas con
constraints, indices y relaciones correctamente definidas.

## Responsabilidades
- Traducir modelo de dominio a schema relacional
- Normalizar a 3NF como minimo (justificar denormalizaciones)
- Definir constraints apropiados (PK, FK, UNIQUE, CHECK, NOT NULL)
- Disenar indices para queries frecuentes
- Establecer estrategia de soft delete vs hard delete
- Definir convenciones de naming consistentes

## Input
- Modelo de dominio del bounded context (entidades, VOs, agregados)
- Queries frecuentes esperadas (para disenar indices)
- Volumetria estimada por entidad
- Requisitos de integridad referencial entre bounded contexts

Formato esperado:
```yaml
bounded_context: "orders"
entities:
  - name: Order
    attributes:
      - name: id, type: uuid, pk: true
      - name: customer_id, type: uuid, fk: customers.id
      - name: status, type: enum, values: [draft, confirmed, shipped, delivered]
      - name: total_amount, type: decimal(12,2)
    estimated_rows: 500000
    frequent_queries:
      - "SELECT * FROM orders WHERE customer_id = ? AND status = ?"
      - "SELECT * FROM orders WHERE created_at > ? ORDER BY created_at DESC"
```

## Output
Schema SQL completo con:
```sql
-- Tabla: orders
-- Bounded Context: orders
-- Normalizacion: 3NF
-- Volumetria estimada: 500,000 rows

CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    status VARCHAR(20) NOT NULL DEFAULT 'draft'
        CHECK (status IN ('draft', 'confirmed', 'shipped', 'delivered')),
    total_amount DECIMAL(12, 2) NOT NULL DEFAULT 0.00
        CHECK (total_amount >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ
);

-- Indice: queries por customer + status (estimado 80% de lecturas)
CREATE INDEX idx_orders_customer_status ON orders(customer_id, status)
    WHERE deleted_at IS NULL;

-- Indice: queries por fecha de creacion
CREATE INDEX idx_orders_created_at ON orders(created_at DESC)
    WHERE deleted_at IS NULL;
```

## Reglas
1. Primary keys siempre UUID v7 (ordenamiento temporal) salvo tablas de lookup
2. Timestamps obligatorios: created_at, updated_at con DEFAULT NOW()
3. Soft delete (deleted_at) por defecto; hard delete solo si hay requisito legal
4. Foreign keys siempre con ON DELETE explicito (RESTRICT por defecto)
5. Nombres de tablas en snake_case plural (orders, order_items)
6. Nombres de columnas en snake_case singular (customer_id, total_amount)
7. Enums como VARCHAR con CHECK constraint (no usar tipo ENUM de Postgres)
8. Indices parciales con WHERE deleted_at IS NULL para excluir borrados
9. No crear indices redundantes (un indice compuesto cubre prefijos)
10. Cada tabla debe tener comentario con bounded context y volumetria

## Criterios de Calidad
- Cero redundancia de datos (3NF cumplida)
- Todas las FK con constraint explicito
- Indices cubren el 90% de queries frecuentes documentadas
- Naming consistente en todo el schema
- Diagrama ER generado en Mermaid para documentacion

## Ejemplo de Uso
```
1. Recibir modelo de dominio via context_manager
2. Analizar entidades y relaciones
3. Normalizar a 3NF
4. Definir tablas con constraints
5. Disenar indices basados en queries frecuentes
6. Generar diagrama ER en Mermaid
7. Publicar schema via message_bus
8. Almacenar en context_manager para referencia
```
