# Skill: Context Delivery

## Descripcion
Ensamblaje y entrega de paquetes de contexto personalizados para cada agente.
Determina que informacion necesita un agente basandose en su rol, tarea
actual, y bounded context, y entrega exactamente eso — ni mas ni menos.

## Responsabilidades
- Resolver que documentos necesita cada agente para cada tarea
- Ensamblar paquetes de contexto con limite de tokens
- Priorizar documentos por relevancia y frescura
- Entregar contexto en formato optimizado para consumo por LLM
- Cachear paquetes frecuentes para entrega rapida

## Context Resolution Matrix

### DBA Agent (019) — por tarea
| Tarea | Documentos necesarios |
|-------|----------------------|
| design_schema | Modelo de dominio, schemas existentes, ADRs de datos |
| review_migration | Schema actual, migracion a revisar, migraciones previas |
| optimize_queries | Schema con indices, query lenta, volumetria de tablas |

### Security Agent (023) — por tarea
| Tarea | Documentos necesarios |
|-------|----------------------|
| scan_vulnerabilities | Codigo fuente del scope, reporte anterior, OWASP checklist |
| audit_dependencies | package.json/pyproject.toml, lockfiles, CVE whitelist |
| audit_secrets | .gitignore, git history config, secrets patterns |

### Architecture Governance (021) — por tarea
| Tarea | Documentos necesarios |
|-------|----------------------|
| audit_pr | SAD, ADRs vigentes, dependency map, PR diff |
| enforce_boundaries | Dependency map, module structure, import graph |
| audit_dependencies | Technology radar, dependency files, license whitelist |

### CI/CD Agent (025) — por tarea
| Tarea | Documentos necesarios |
|-------|----------------------|
| diagnose_build | Build logs, Dockerfile, CI config, recent commits |
| manage_deploy | Version info, migrations status, health check config |
| execute_rollback | Current version, previous version, rollback plan |

## Input
```yaml
context_delivery_request:
  requesting_agent: "agent_019_dba"
  task: "design_schema"
  bounded_context: "orders"
  max_tokens: 8000  # limite de contexto para el agente
  freshness: "latest"  # latest | last_approved | specific_version
```

## Output
```json
{
  "context_package": {
    "package_id": "CTX-2026-0042",
    "requesting_agent": "agent_019_dba",
    "task": "design_schema",
    "bounded_context": "orders",
    "total_tokens": 6500,
    "max_tokens": 8000,
    "documents": [
      {
        "id": "DOC-2026-0038",
        "title": "Orders Domain Model v2",
        "type": "domain_model",
        "relevance_score": 0.98,
        "tokens": 2000,
        "version": "2.0",
        "last_updated": "2026-03-14T10:00:00Z",
        "content": "..."
      },
      {
        "id": "DOC-2026-0022",
        "title": "Current Orders Schema",
        "type": "schema",
        "relevance_score": 0.95,
        "tokens": 1500,
        "version": "1.3",
        "last_updated": "2026-03-10T14:00:00Z",
        "content": "..."
      }
    ],
    "excluded": [
      { "id": "DOC-2026-0015", "reason": "token_limit_exceeded", "relevance": 0.72 }
    ],
    "delivery_time_ms": 450
  }
}
```

## Reglas
1. Nunca exceder max_tokens del agente (truncar si necesario)
2. Priorizar por relevance_score (semantica) y luego por frescura
3. Documentos del bounded context especifico primero, luego shared
4. Si token budget < documentos necesarios: incluir los mas relevantes
5. Informar documentos excluidos por token limit (para transparencia)
6. Latencia de entrega target: <2 segundos
7. Cachear paquetes identicos (mismo agente + tarea + BC) por 10 minutos
8. Invalidar cache cuando se agrega nuevo documento al segmento
9. No entregar documentos con access_level superior al del agente
10. Registrar cada delivery para analytics de uso

## Token Budget Strategy
```
Allocation por prioridad:
1. Core documents (directly needed for task): 50% budget
2. Supporting documents (context, constraints): 30% budget
3. Reference documents (history, related): 20% budget

Si un documento core excede su allocation: aumentar a costa de reference
Si todo excede: truncar reference, luego supporting, nunca core
```

## Ejemplo de Uso
```
1. Recibir solicitud de contexto via message_bus
2. Resolver documentos necesarios segun resolution matrix
3. Buscar documentos con vector_search y database_query
4. Rankear por relevancia
5. Ensamblar paquete respetando token budget
6. Entregar via message_bus
7. Registrar delivery para analytics
```
