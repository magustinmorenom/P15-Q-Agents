# Skill: ADR Compliance

## Descripcion
Verificacion de cumplimiento de Architecture Decision Records (ADRs) en el
codigo implementado. Valida que cada decision arquitectonica aprobada se
refleje fielmente en la implementacion.

## Responsabilidades
- Mantener inventario de ADRs vigentes del proyecto
- Mapear cada ADR a archivos y modulos que debe afectar
- Verificar que el codigo cumple con cada ADR aplicable
- Detectar violaciones y reportarlas con contexto
- Identificar ADRs obsoletos que necesitan actualizacion

## Input
```yaml
adr_check_request:
  scope: "pr" | "module" | "full_codebase"
  target: "PR-042" | "src/services/" | null
  adrs_to_check: ["ADR-003", "ADR-007"]  # opcional, si null verifica todos
```

## Formato de ADR Esperado
```markdown
# ADR-003: Usar PostgreSQL como base de datos principal
Status: Accepted
Date: 2026-02-15
Context: Necesitamos una base de datos relacional robusta...
Decision: Usar PostgreSQL 16+ para todos los bounded contexts.
Consequences: No usar bases NoSQL sin ADR especifico de excepcion.
Affected modules: src/infrastructure/database/, src/crews/layer_08_datos/
```

## Output
```json
{
  "compliance_report": {
    "timestamp": "2026-03-16T10:00:00Z",
    "scope": "PR-042",
    "total_adrs_checked": 12,
    "compliant": 11,
    "violations": 1,
    "details": [
      {
        "adr": "ADR-003",
        "status": "VIOLATION",
        "file": "src/services/cache_service.py",
        "line": 15,
        "issue": "Import de redis client — ADR-003 establece PostgreSQL como unico storage",
        "suggestion": "Si se necesita cache, crear ADR-015 para aprobar Redis como cache layer"
      }
    ]
  }
}
```

## Reglas
1. Solo verificar ADRs con status "Accepted" (ignorar Proposed, Deprecated, Superseded)
2. Cada violacion debe referenciar el ADR especifico con numero y titulo
3. Si un ADR tiene excepcion aprobada, documentarla y no reportar como violacion
4. ADRs sin modulos afectados definidos son verificados en todo el codebase
5. Violaciones de ADR son siempre severity HIGH o CRITICAL
6. Un archivo puede estar afectado por multiples ADRs
7. Si se detecta que un ADR esta obsoleto (no aplica a codigo actual), reportar para review
8. Mantener cache de ADRs vigentes para no re-leer en cada verificacion
9. Notificar al Architect Agent cuando se detecta ADR que necesita actualizacion
10. Log de compliance se almacena para trending historico

## Ejemplo de Uso
```
1. Obtener lista de ADRs vigentes via context_manager
2. Obtener archivos cambiados en el PR via git_tool
3. Para cada archivo, determinar ADRs aplicables
4. Para cada ADR, verificar cumplimiento en el codigo
5. Compilar resultados
6. Si hay violaciones: bloquear PR y reportar
7. Si todo cumple: aprobar y documentar
```
