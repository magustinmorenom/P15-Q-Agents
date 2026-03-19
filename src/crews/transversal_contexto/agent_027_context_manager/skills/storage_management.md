# Skill: Storage Management

## Descripcion
Gestion del almacenamiento fisico de documentos y artefactos del proyecto.
Define estrategias de almacenamiento, organizacion de archivos, politicas
de retencion, y monitoreo de uso de espacio.

## Responsabilidades
- Organizar documentos en estructura de directorios coherente
- Gestionar almacenamiento en filesystem y base de datos
- Aplicar politicas de retencion y archivado
- Monitorear uso de espacio y optimizar
- Garantizar integridad de documentos almacenados

## Estructura de Almacenamiento
```
context_store/
  schemas/
    orders/
      orders_schema_v1.0.sql
      orders_schema_v1.1.sql
      orders_schema_v2.0.sql
    payments/
      ...
  adrs/
    ADR-001_use_crewai.md
    ADR-002_message_bus.md
    ...
  contracts/
    api/
      orders-api-v2.yaml
    events/
      order-created-v1.yaml
    messages/
      agent-protocol-v1.yaml
  reports/
    security/
      SECREPORT-2026-v1.1.0.json
      SECREPORT-2026-v1.2.0.json
    governance/
      GOV-2026-S04.json
      GOV-2026-S05.json
    drift/
      DRIFT-2026-S05.json
  planning/
    sprints/
      S05_planning.yaml
      S05_review.yaml
    backlog/
      backlog_current.yaml
  metadata/
    document_registry.db
    vector_index.bin
    version_history.db
```

## Politicas de Retencion

### Por Tipo de Documento
| Tipo | Active | Deprecated | Archived | Deleted |
|------|--------|-----------|----------|---------|
| ADR | Indefinido | Indefinido | Nunca | Nunca |
| Schema | Ultima version | 3 versiones | Todas las demas | Nunca |
| Contract | Ultima + 1 anterior | 2 versiones | Todas las demas | Nunca |
| Report | Ultimo + 5 anteriores | N/A | Despues de 6 meses | Despues de 2 anos |
| Plan | Sprint actual + 2 ant | N/A | Despues de 3 meses | Despues de 1 ano |
| Code | Link a repo (no almacenar) | N/A | N/A | N/A |

### Por Bounded Context
Cada BC tiene un budget de almacenamiento:
- Active documents: max 100MB por BC
- Archived documents: max 500MB por BC
- Si excede: comprimir archived, alertar si active excede

## Input
```yaml
storage_request:
  action: "store" | "retrieve" | "archive" | "delete" | "stats"
  document_id: "DOC-2026-0042"
  content: "..."  # solo para store
  path_override: null  # usar organizacion automatica
```

## Output
```json
{
  "storage_result": {
    "action": "store",
    "document_id": "DOC-2026-0042",
    "path": "context_store/schemas/orders/orders_schema_v2.0.sql",
    "size_bytes": 4500,
    "checksum": "sha256:abc123...",
    "timestamp": "2026-03-16T10:00:00Z",
    "storage_stats": {
      "total_documents": 342,
      "total_size_mb": 45.2,
      "by_type": {
        "schemas": { "count": 28, "size_mb": 1.2 },
        "adrs": { "count": 15, "size_mb": 0.3 },
        "reports": { "count": 120, "size_mb": 25.8 },
        "contracts": { "count": 22, "size_mb": 0.8 }
      },
      "by_bounded_context": {
        "orders": { "count": 45, "size_mb": 8.5 },
        "payments": { "count": 38, "size_mb": 7.2 }
      }
    }
  }
}
```

## Reglas
1. Todo documento almacenado tiene checksum para integridad
2. Nunca sobrescribir — siempre crear nueva version
3. Archivos de codigo no se copian — solo se almacena referencia (path)
4. Documentos archivados se comprimen (gzip)
5. Backup diario de document_registry.db y vector_index.bin
6. Si storage >80% de budget: ejecutar archivado automatico
7. Documentos eliminados se mueven a trash (30 dias) antes de borrado real
8. Path de almacenamiento sigue convencion: tipo/bounded_context/nombre_vN.ext
9. Metadata siempre en base de datos, contenido en filesystem
10. Verificar integridad (checksum) en cada retrieval

## Monitoreo de Storage
```json
{
  "storage_health": {
    "total_capacity_mb": 1000,
    "used_mb": 45.2,
    "usage_percent": 4.5,
    "documents_total": 342,
    "documents_active": 180,
    "documents_archived": 162,
    "orphaned_files": 0,
    "integrity_check": {
      "last_run": "2026-03-16T02:00:00Z",
      "files_checked": 342,
      "corrupted": 0
    }
  }
}
```

## Ejemplo de Uso
```
1. Recibir documento para almacenar
2. Determinar path basado en tipo y bounded_context
3. Calcular checksum del contenido
4. Escribir archivo con file_writer
5. Registrar metadata en database_query
6. Actualizar stats
7. Si budget cercano al limite: trigger archivado
8. Retornar confirmacion con path y checksum
```
