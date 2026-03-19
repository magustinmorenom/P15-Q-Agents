# Skill: GO/NO GO Decision

## Descripcion
Proceso formal de toma de decision GO/NO GO/CONDITIONAL GO para release
a produccion. Combina datos cuantitativos de validaciones con criterios
de decision predefinidos para emitir un veredicto objetivo y documentado.

## Responsabilidades
- Evaluar matriz de validacion contra criterios de decision
- Emitir veredicto GO/NO GO/CONDITIONAL GO con justificacion
- Documentar el proceso de decision para auditoria
- Gestionar condiciones de CONDITIONAL GO
- Firmar y publicar el documento de release

## Criterios de Decision

### GO - Autorizado para produccion
Todos los siguientes deben cumplirse:
```
[x] Todos los validadores primarios: APPROVED
[x] Checklist items criticos: 100% PASS
[x] Security score: >= 80
[x] Governance score: >= 70
[x] Staging stable: >= 1 hora
[x] Test coverage: >= threshold
[x] Zero vulnerabilidades CRITICAL
[x] Zero secrets expuestos
```

### CONDITIONAL GO - Autorizado con condiciones
Al menos uno de los siguientes:
```
[ ] Validador primario en CONDITIONAL (no BLOCKED)
[ ] Checklist items no-criticos FAIL (con plan de remediacion)
[ ] Security score 60-79 (con plan de mejora <7 dias)
[ ] Governance score 50-69 (con plan de correccion)
```
Condiciones deben ser:
- Documentadas con deadline
- Aceptadas por stakeholder responsable
- Monitoreables post-release

### NO GO - No autorizado
Cualquiera de los siguientes:
```
[ ] Validador primario BLOCKED
[ ] Checklist item critico FAIL
[ ] Security score < 60
[ ] Vulnerabilidad CRITICAL sin mitigacion
[ ] Staging inestable
[ ] Test failures en critical path
[ ] Migracion no aprobada por DBA
```

## Input
```yaml
go_nogo_request:
  version: "v1.2.0"
  validation_matrix_id: "VM-2026-0042"
  checklist_result_id: "CL-2026-0042"
  override_requested: false  # true si CTO solicita override
```

## Output
```json
{
  "release_decision": {
    "document_id": "RD-2026-v1.2.0",
    "version": "v1.2.0",
    "timestamp": "2026-03-16T10:00:00Z",
    "verdict": "CONDITIONAL_GO",
    "justification": "All critical checks pass. Security has 2 HIGH findings with accepted mitigation plan.",
    "validation_summary": {
      "primary_validators": "5/5 approved (1 conditional)",
      "checklist_critical": "18/18 PASS",
      "checklist_total": "22/25 PASS",
      "security_score": 75,
      "governance_score": 82
    },
    "conditions": [
      {
        "id": "COND-001",
        "description": "Fix 2 HIGH security vulnerabilities",
        "deadline": "2026-03-23",
        "owner": "agent_006_backend",
        "accepted_by": "CTO",
        "monitoring": "agent_023 weekly scan"
      }
    ],
    "blocking_issues": [],
    "next_steps": [
      "CI/CD Agent (agent_025) authorized to deploy to production",
      "Monitor security conditions post-deploy",
      "Schedule follow-up scan for 2026-03-23"
    ],
    "signature": {
      "agent": "agent_026_release_validation",
      "timestamp": "2026-03-16T10:00:00Z",
      "document_hash": "sha256:abc123def456..."
    }
  }
}
```

## Reglas
1. El veredicto se basa SOLO en datos objetivos — no en presion de timeline
2. NO GO no puede ser overridden sin aprobacion explicita del CTO + documentacion
3. Override de NO GO se documenta con riesgo aceptado y responsable
4. CONDITIONAL GO tiene fecha limite para cumplir condiciones
5. Si condiciones de CONDITIONAL GO no se cumplen al deadline: revertir release
6. Documento de decision es inmutable post-firma
7. Cada decision genera un hash para integridad
8. El documento se publica a TODOS los stakeholders via message_bus
9. Historico de decisiones se almacena para auditoria y mejora continua
10. Si hay duda entre CONDITIONAL GO y NO GO: elegir NO GO (principio de precaucion)

## Proceso de Override
Solo para situaciones excepcionales:
1. CTO solicita override con justificacion escrita
2. Release Validation documenta riesgo residual
3. Plan de mitigacion obligatorio
4. Monitoring intensivo post-deploy (health checks cada 1 min por 30 min)
5. Rollback plan verificado y listo
6. Override se registra para post-mortem y mejora de proceso

## Ejemplo de Uso
```
1. Obtener validation matrix y checklist results
2. Evaluar contra criterios de GO/CONDITIONAL/NO GO
3. Si CONDITIONAL: documentar condiciones con deadlines
4. Emitir veredicto con justificacion
5. Firmar documento (timestamp + hash)
6. Publicar via message_bus
7. Si GO/CONDITIONAL GO: autorizar deploy
8. Si NO GO: listar acciones y re-schedule
9. Archivar en context_manager
```
