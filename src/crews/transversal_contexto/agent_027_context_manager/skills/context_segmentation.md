# Skill: Context Segmentation

## Descripcion
Segmentacion inteligente del conocimiento del proyecto por bounded context,
dominio, tipo de documento y nivel de acceso. Asegura que cada agente reciba
solo el contexto relevante a su funcion, reduciendo ruido y mejorando
precision.

## Responsabilidades
- Clasificar cada documento en bounded context(s)
- Asignar tags de dominio y tipo
- Definir nivel de acceso por agente/rol
- Mantener el mapa de segmentos actualizado
- Resolver conflictos de clasificacion

## Segmentos de Contexto

### Por Bounded Context
| Bounded Context | Contenido | Agentes Principales |
|----------------|-----------|-------------------|
| auth | Autenticacion, autorizacion, sesiones | 006, 023, 021 |
| orders | Ordenes, carrito, checkout | 006, 019, 017 |
| payments | Pagos, facturacion, refunds | 006, 019, 023 |
| users | Perfiles, preferencias, roles | 006, 019, 014 |
| notifications | Emails, push, webhooks | 006, 010, 025 |
| shared | Tipos compartidos, eventos, errores | Todos |
| infrastructure | Config, tools, deployment | 025, 027 |

### Por Tipo de Documento
| Tipo | Formato | Retencion |
|------|---------|-----------|
| ADR | Markdown | Permanente |
| Schema | SQL/YAML | Versionado |
| Contract | OpenAPI/AsyncAPI | Versionado |
| Report | JSON/Markdown | Ultimo + 5 anteriores |
| Code | Python/TypeScript | Link a repo (no copia) |
| Plan | YAML/JSON | Sprint actual + 2 anteriores |
| Config | YAML/ENV | Version actual |

### Por Nivel de Acceso
| Nivel | Quien | Que puede ver |
|-------|-------|--------------|
| Public | Todos los agentes | Shared kernel, ADRs, contratos |
| Domain | Agentes del bounded context | Documentos del dominio |
| Control | Agentes de control (layer 09) | Reportes, metricas, auditorias |
| Restricted | Agentes especificos | Security reports, credentials config |

## Input
```yaml
segmentation_request:
  document_id: "DOC-2026-0042"
  content: "..."
  metadata:
    author: "agent_019_dba"
    type: "schema"
    title: "Orders schema v3"
```

## Output
```json
{
  "segmentation": {
    "document_id": "DOC-2026-0042",
    "bounded_contexts": ["orders"],
    "domain_tags": ["database", "schema", "orders", "e-commerce"],
    "document_type": "schema",
    "access_level": "domain",
    "authorized_agents": ["agent_006", "agent_019", "agent_017", "agent_021"],
    "segment_path": "contexts/orders/schemas/",
    "cross_references": ["DOC-2026-0038", "ADR-005"]
  }
}
```

## Reglas
1. Un documento puede pertenecer a maximo 3 bounded contexts
2. Si pertenece a >3, probablemente deberia estar en shared
3. Nivel de acceso por defecto: domain (no public)
4. Security reports siempre restricted
5. ADRs y contratos siempre public (todos necesitan saber)
6. Code references no se copian — se mantiene link al repo
7. Reportes viejos se archivan (accesibles pero no en busqueda principal)
8. Cada segmento tiene un agente owner (responsable de su contenido)
9. Cross-references se generan automaticamente basadas en menciones
10. Mapa de segmentos se actualiza cada vez que se agrega documento

## Algoritmo de Clasificacion
```
1. Analizar contenido del documento
2. Extraer entities mencionadas (tablas, endpoints, agentes)
3. Mapear entities a bounded contexts
4. Si entity pertenece a un solo BC -> clasificar en ese BC
5. Si entity cruza BCs -> clasificar en los BCs relevantes (max 3)
6. Si entity es generica -> clasificar como shared
7. Verificar tipo de documento por extension y contenido
8. Asignar nivel de acceso por tipo y BC
9. Generar tags de dominio
10. Registrar segmentacion
```

## Ejemplo de Uso
```
1. Recibir documento nuevo via message_bus
2. Analizar contenido y metadata
3. Ejecutar algoritmo de clasificacion
4. Asignar bounded context, tipo, nivel de acceso
5. Generar tags y cross-references
6. Registrar segmentacion en database
7. Notificar agentes autorizados
```
