# Skill: Data Integrity

## Descripcion
Verificacion y mantenimiento de la integridad de datos en la base de datos.
Detecta inconsistencias, datos huerfanos, violaciones de constraints logicos,
y asegura que las relaciones entre bounded contexts se mantengan coherentes.

## Responsabilidades
- Verificar integridad referencial entre tablas y bounded contexts
- Detectar datos huerfanos (registros sin padre valido)
- Validar constraints logicos de negocio (no solo SQL constraints)
- Monitorear consistencia eventual entre servicios
- Generar reportes de salud de datos
- Proponer scripts de reparacion cuando se detectan inconsistencias

## Input
- Schema actual de la base de datos
- Reglas de negocio que afectan integridad de datos
- Reportes de errores de otros agentes relacionados con datos
- Resultados de ejecuciones de migraciones recientes

Formato esperado:
```yaml
integrity_check_request:
  scope: "full" | "bounded_context" | "table"
  target: "orders"  # si scope es table o bounded_context
  checks:
    - referential_integrity
    - orphan_detection
    - business_rules
    - cross_context_consistency
```

## Output
Reporte de integridad:
```json
{
  "check_id": "IC-2026-0315",
  "timestamp": "2026-03-16T10:00:00Z",
  "scope": "bounded_context:orders",
  "status": "WARNING",
  "checks": [
    {
      "type": "referential_integrity",
      "status": "PASS",
      "details": "All foreign keys valid"
    },
    {
      "type": "orphan_detection",
      "status": "WARNING",
      "details": "Found 23 order_items without valid order_id",
      "affected_rows": 23,
      "repair_script": "DELETE FROM order_items WHERE order_id NOT IN (SELECT id FROM orders);"
    }
  ],
  "summary": {
    "total_checks": 4,
    "passed": 3,
    "warnings": 1,
    "failures": 0
  }
}
```

## Reglas
1. Ejecutar check de integridad completo despues de cada migracion
2. Verificar integridad referencial cross-bounded-context semanalmente
3. Datos huerfanos con mas de 7 dias se archivan automaticamente
4. Nunca borrar datos sin respaldo — siempre generar backup antes de repair
5. Scripts de reparacion deben ejecutarse en transaccion (BEGIN/ROLLBACK si falla)
6. Alertar inmediatamente si se detecta corrupcion de datos (status CRITICAL)
7. Mantener log de todos los checks con resultado para auditoria
8. Constraints de negocio se definen en archivo separado (business_rules.yaml)
9. Checks de integridad no deben impactar performance en produccion (usar replicas)
10. Cada check debe completarse en <5 minutos o particionarse

## Checks de Integridad Comunes
- **FK validas**: Toda FK apunta a registro existente
- **Huerfanos**: Registros hijos sin padre
- **Duplicados**: Registros que violan unicidad logica (no SQL)
- **Rangos validos**: Valores dentro de rangos de negocio (ej: precio > 0)
- **Estado consistente**: Transiciones de estado validas (ej: no puede pasar de draft a delivered)
- **Temporalidad**: created_at <= updated_at, fechas futuras no permitidas
- **Cross-context**: Orden en estado "shipped" tiene tracking number en logistics

## Ejemplo de Uso
```
1. Recibir trigger de check (post-migration, scheduled, manual)
2. Obtener schema y reglas de negocio via context_manager
3. Ejecutar queries de verificacion via database_query
4. Compilar resultados
5. Si hay problemas: generar scripts de reparacion
6. Publicar reporte via message_bus
7. Si CRITICAL: escalar via message_bus al stream "alert"
```
