# Skill: Versioning

## Descripcion
Versionado de todos los documentos y artefactos del proyecto. Mantiene
historial completo de cambios, permite acceder a versiones anteriores,
y detecta conflictos de versionado.

## Responsabilidades
- Asignar versiones a documentos nuevos y actualizaciones
- Mantener historial completo de versiones
- Detectar y resolver conflictos de version
- Soportar acceso a cualquier version historica
- Gestionar lifecycle de versiones (active, deprecated, archived)

## Esquema de Versionado
Usa Semantic Versioning adaptado para documentos:
```
MAJOR.MINOR (sin patch para documentos)

MAJOR: Cambio incompatible (nuevo schema, breaking contract change)
MINOR: Extension compatible (nuevo campo opcional, nueva seccion)

Ejemplos:
  Schema orders v1.0 -> v1.1 (nueva columna nullable)
  Schema orders v1.1 -> v2.0 (reestructuracion de tablas)
  ADR-003 v1.0 -> v1.1 (aclaracion, sin cambio de decision)
  ADR-003 v1.1 -> v2.0 (decision cambiada/superseded)
```

## Version Lifecycle
```
DRAFT -> ACTIVE -> DEPRECATED -> ARCHIVED

DRAFT: Documento en progreso, no visible para otros agentes
ACTIVE: Version vigente, entregada en context packages
DEPRECATED: Reemplazada por nueva version, visible pero con warning
ARCHIVED: No visible en busquedas normales, accesible por ID
```

## Input
```yaml
version_request:
  action: "create" | "update" | "deprecate" | "archive" | "get_history"
  document_id: "DOC-2026-0038"
  new_content: "..."  # solo para create/update
  change_type: "major" | "minor"  # solo para update
  change_description: "Added shipping_method column"
```

## Output
```json
{
  "version_result": {
    "document_id": "DOC-2026-0038",
    "action": "update",
    "previous_version": "1.1",
    "new_version": "1.2",
    "lifecycle": "ACTIVE",
    "change_description": "Added shipping_method column",
    "author": "agent_019_dba",
    "timestamp": "2026-03-16T10:00:00Z",
    "diff_summary": "+1 column, +1 index",
    "history": [
      { "version": "1.0", "date": "2026-02-15", "author": "agent_019", "description": "Initial schema" },
      { "version": "1.1", "date": "2026-03-01", "author": "agent_019", "description": "Added status enum" },
      { "version": "1.2", "date": "2026-03-16", "author": "agent_019", "description": "Added shipping_method" }
    ]
  }
}
```

## Reglas
1. Todo documento debe tener version desde su creacion (v1.0 initial)
2. Actualizaciones crean nueva version — nunca sobrescriben la anterior
3. Solo una version puede estar ACTIVE para un documento
4. Al activar nueva version, la anterior pasa a DEPRECATED automaticamente
5. DEPRECATED se archiva despues de 3 sprints sin acceso
6. Conflicto de version: dos agentes actualizan el mismo documento simultaneamente
   -> Resolver con last-write-wins + notificacion al primero
7. Historial de versiones es inmutable (no se puede borrar)
8. Cada version registra: author, timestamp, change_description, diff
9. Acceso a version historica no afecta lifecycle (no reactiva deprecated)
10. Version DRAFT solo visible para el author hasta que se active

## Deteccion de Conflictos
```
Conflicto ocurre cuando:
1. Agent A lee version 1.2
2. Agent B actualiza a version 1.3
3. Agent A intenta actualizar basandose en 1.2

Resolucion:
- Si cambios no se solapan: merge automatico
- Si cambios se solapan: last-write-wins + notificar primer author
- Log del conflicto para auditoria
```

## Ejemplo de Uso
```
1. Recibir solicitud de versionado
2. Si create: asignar v1.0, lifecycle DRAFT
3. Si update: incrementar version segun change_type
4. Almacenar nueva version
5. Actualizar lifecycle (deprecate anterior, activate nueva)
6. Generar diff entre versiones
7. Registrar en historial
8. Notificar agentes interesados via message_bus
```
