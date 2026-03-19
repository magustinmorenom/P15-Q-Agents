# Skill: Dependency Audit

## Descripcion
Auditoria de dependencias externas del proyecto (libraries, frameworks,
packages). Verifica que esten aprobadas, actualizadas, seguras y con
licencias compatibles.

## Responsabilidades
- Escanear archivos de dependencias del proyecto
- Verificar contra lista de tecnologias aprobadas (technology radar)
- Detectar dependencias con CVEs conocidos
- Verificar compatibilidad de licencias
- Detectar dependencias duplicadas o redundantes
- Monitorear versiones desactualizadas

## Input
```yaml
dependency_audit_request:
  scope: "python" | "javascript" | "all"
  files:
    - "pyproject.toml"
    - "requirements.txt"
    - "package.json"
  technology_radar_version: "2026-Q1"
```

## Output
```json
{
  "dependency_audit": {
    "timestamp": "2026-03-16T10:00:00Z",
    "total_direct": 45,
    "total_transitive": 230,
    "approved": 42,
    "needs_review": 2,
    "blocked": 1,
    "categories": {
      "security": [
        { "package": "requests", "version": "2.28.0", "cve": "CVE-2026-1234", "severity": "HIGH", "fix": "upgrade to 2.31.0+" }
      ],
      "license": [
        { "package": "gpl-lib", "version": "1.0.0", "license": "GPL-3.0", "status": "BLOCKED", "reason": "GPL incompatible with project license" }
      ],
      "outdated": [
        { "package": "fastapi", "current": "0.100.0", "latest": "0.115.0", "majors_behind": 0, "minors_behind": 15 }
      ],
      "duplicated": [
        { "purpose": "HTTP client", "packages": ["requests", "httpx"], "recommendation": "Consolidar en httpx" }
      ],
      "unapproved": [
        { "package": "unknown-lib", "version": "3.0.0", "status": "NEEDS_REVIEW", "action": "Submit for technology radar review" }
      ]
    }
  }
}
```

## Technology Radar Categories
| Ring | Significado | Accion |
|------|-------------|--------|
| Adopt | Recomendado para uso general | Usar libremente |
| Trial | Aprobado para proyectos nuevos | Usar con monitoreo |
| Assess | En evaluacion | Solo con aprobacion explicita |
| Hold | No usar en proyectos nuevos | Migrar si se usa actualmente |
| Blocked | Prohibido | Remover inmediatamente |

## Reglas
1. Dependencias con CVE severity HIGH o CRITICAL son bloqueo inmediato
2. Dependencias GPL sin aprobacion explicita son bloqueo
3. Versiones deben estar pinneadas (no "^", "~", "*", "latest")
4. Maximo 2 major versions de atraso (ej: si latest es 5.x, minimo 3.x)
5. No duplicar dependencias para el mismo proposito
6. Dependencias de desarrollo (devDependencies) tienen reglas relajadas
7. Cada dependencia nueva requiere justificacion y aprobacion
8. Transitive dependencies se auditan pero con menor prioridad
9. Lockfiles (poetry.lock, package-lock.json) deben existir y estar committed
10. Auditoria se ejecuta en cada PR que modifique archivos de dependencias

## Licencias Permitidas
- MIT: Permitida sin restricciones
- Apache 2.0: Permitida sin restricciones
- BSD (2-clause, 3-clause): Permitida sin restricciones
- ISC: Permitida sin restricciones
- MPL 2.0: Permitida con revision
- LGPL: Caso por caso (requiere ADR)
- GPL: Bloqueada por defecto (requiere excepcion explicita)
- AGPL: Bloqueada sin excepcion
- Unlicensed: Bloqueada (riesgo legal)

## Ejemplo de Uso
```
1. Leer archivos de dependencias con file_read
2. Parsear dependencias directas y versiones
3. Consultar technology radar via context_manager
4. Verificar cada dependencia contra radar
5. Consultar CVE databases para vulnerabilidades
6. Verificar licencias
7. Detectar duplicados por proposito
8. Compilar reporte
9. Publicar via message_bus
```
