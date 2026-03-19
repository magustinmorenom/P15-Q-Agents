# Skill: Security Report

## Descripcion
Generacion de reportes consolidados de seguridad para stakeholders y para
el proceso de release. Combina hallazgos de vulnerability scanning,
dependency security, OWASP testing y secrets audit en un reporte ejecutivo
con veredicto GO/NO GO.

## Responsabilidades
- Consolidar hallazgos de todas las auditorias de seguridad
- Calcular security score del release
- Determinar veredicto GO/NO GO/CONDITIONAL GO
- Generar plan de remediacion priorizado
- Producir reporte para Release Validation Agent
- Mantener historial para trending

## Security Score Calculation
```
Base: 100 puntos

Deducciones:
- Cada vulnerabilidad CRITICAL: -20 puntos
- Cada vulnerabilidad HIGH: -10 puntos
- Cada vulnerabilidad MEDIUM: -5 puntos
- Cada vulnerabilidad LOW: -2 puntos
- Cada secret expuesto: -15 puntos
- Cada dependencia con CVE HIGH+: -10 puntos
- OWASP test failures: -5 por test

Bonus:
- Todas las vuln del release anterior fixeadas: +5
- Zero secrets encontrados: +5
- OWASP score >90%: +5

Score minimo: 0
```

## Veredicto
| Score | Veredicto | Condicion |
|-------|-----------|-----------|
| 80-100 | GO | Sin vulnerabilidades CRITICAL, max 2 HIGH con mitigacion |
| 60-79 | CONDITIONAL GO | Sin CRITICAL, HIGHs tienen plan de fix <7 dias |
| 40-59 | CONDITIONAL GO | Con mitigaciones documentadas y aceptacion de riesgo por CTO |
| 0-39 | NO GO | Release bloqueado hasta remediacion |

Regla absoluta: cualquier vulnerabilidad CRITICAL sin mitigacion = NO GO
independientemente del score.

## Input
```yaml
security_report_request:
  release_version: "v1.2.0"
  sources:
    - vulnerability_scan: "VULN-2026-0042"
    - dependency_audit: "DEP-2026-0042"
    - owasp_test: "OWASP-2026-0042"
    - secrets_audit: "SEC-2026-0042"
  previous_report: "SECREPORT-2026-v1.1.0"
```

## Output
```json
{
  "security_report": {
    "report_id": "SECREPORT-2026-v1.2.0",
    "release": "v1.2.0",
    "timestamp": "2026-03-16T10:00:00Z",
    "security_score": 75,
    "verdict": "CONDITIONAL_GO",
    "summary": {
      "vulnerabilities": { "critical": 0, "high": 2, "medium": 5, "low": 8 },
      "secrets_exposed": 0,
      "dependency_cves": 1,
      "owasp_score": 85
    },
    "blocking_issues": [],
    "conditional_issues": [
      {
        "id": "V042",
        "severity": "HIGH",
        "description": "IDOR in /api/orders/:id endpoint",
        "mitigation": "Rate limiting + logging in place, fix ETA 3 days",
        "accepted_by": "CTO"
      }
    ],
    "remediation_plan": [
      { "priority": 1, "id": "V042", "eta": "3 days", "assignee": "agent_006" },
      { "priority": 2, "id": "V043", "eta": "5 days", "assignee": "agent_006" }
    ],
    "comparison_with_previous": {
      "score_change": "+5",
      "new_issues": 2,
      "resolved_issues": 4,
      "trend": "improving"
    }
  }
}
```

## Reglas
1. El reporte es el documento oficial de seguridad para el release
2. Veredicto NO GO no puede ser overridden sin autorizacion del CTO
3. CONDITIONAL GO requiere documentar cada condicion y aceptacion de riesgo
4. Excepciones aceptadas tienen fecha de expiracion (no son permanentes)
5. Cada release debe tener un security report — sin report = NO GO
6. Reporte se firma con timestamp + hash para integridad
7. Comparacion con release anterior es obligatoria (detectar regresiones)
8. Plan de remediacion debe tener fechas y responsables concretos
9. Reporte se almacena inmutable en context_manager
10. Reporte se envia via message_bus al Release Validation Agent

## Ejemplo de Uso
```
1. Obtener resultados de todas las auditorias via context_manager
2. Consolidar hallazgos
3. Calcular security score
4. Determinar veredicto
5. Comparar con release anterior
6. Generar plan de remediacion
7. Compilar reporte
8. Firmar con timestamp + hash
9. Publicar via message_bus al Release Validation Agent
10. Archivar en context_manager
```
