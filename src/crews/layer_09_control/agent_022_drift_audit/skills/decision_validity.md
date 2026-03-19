# Skill: Decision Validity

## Descripcion
Evaluacion de la vigencia y validez de decisiones arquitectonicas y de
proyecto. Determina si las decisiones tomadas siguen siendo optimas dado
el contexto actual, evidencia nueva y cambios en el entorno.

## Responsabilidades
- Evaluar periodicamente cada ADR contra contexto actual
- Detectar cuando el contexto que motivo una decision ha cambiado
- Identificar decisiones contradictoras entre si
- Proponer revisiones con evidencia concreta
- Mantener registro de validez de decisiones en el tiempo

## Criterios de Invalidacion

### 1. Contexto Cambiado
La situacion que origino la decision ya no existe:
- Restriccion de presupuesto que ya no aplica
- Requisito de cliente que fue removido
- Restriccion tecnica que fue superada por nueva version

### 2. Evidencia Contraria
Los datos de ejecucion contradicen la hipotesis de la decision:
- Se eligio DB por performance, pero benchmarks muestran que no cumple
- Se eligio framework por productividad, pero velocity no mejoro
- Se eligio patron por simplicidad, pero resulto mas complejo

### 3. Dependencia Rota
La decision dependia de otra que fue revertida o modificada:
- ADR-005 dependia de ADR-003, y ADR-003 fue superseded
- Decision de usar libreria X que fue removida del tech radar

### 4. Obsolescencia
La tecnologia o enfoque elegido fue deprecado o abandonado:
- Library sin mantenimiento en ultimos 12 meses
- Framework con CVE critica sin fix disponible
- Patron reconocido como anti-pattern por la comunidad

### 5. Conflicto Interno
Dos decisiones vigentes se contradicen:
- ADR-003 dice "PostgreSQL only" pero ADR-012 aprueba Redis
- Principio de "microservices" contradice decision de "monorepo"

## Input
```yaml
decision_validation:
  decisions_source: "context_manager"
  evidence_source: "metrics_calculator"
  scope: "all" | "specific"
  decision_ids: ["ADR-003", "ADR-007"]  # si scope es specific
```

## Output
```json
{
  "decision_validity_report": {
    "timestamp": "2026-03-16T10:00:00Z",
    "total_decisions": 15,
    "valid": 12,
    "questionable": 2,
    "invalid": 1,
    "details": [
      {
        "decision": "ADR-007",
        "title": "Use Redis for session caching",
        "original_context": "Need sub-ms response for session lookups",
        "status": "QUESTIONABLE",
        "reason": "context_changed",
        "evidence": "PostgreSQL with connection pooling achieves 2ms avg, Redis achieves 0.5ms. Difference is negligible for our 200 RPS load.",
        "impact_of_keeping": "Extra infrastructure cost ($50/mo), additional failure point",
        "impact_of_changing": "Minimal refactoring (session store is abstracted behind interface)",
        "priority": "next_review",
        "recommendation": "Consider removing Redis and using PostgreSQL for sessions to simplify stack"
      }
    ]
  }
}
```

## Reglas
1. Nunca invalidar una decision unilateralmente — solo recomendar revision
2. Toda recomendacion debe tener evidencia cuantitativa, no opiniones
3. "Questionable" no significa "wrong" — significa "merece revision"
4. Prioridades de revision: urgent (bloquea progreso), next_review (proximo sprint), informative (cuando haya tiempo)
5. Conflictos entre decisiones son siempre priority "urgent"
6. No recomendar cambio si el costo de cambiar > costo de mantener
7. Considerar sunk cost: trabajo ya hecho basado en la decision
8. Evaluacion se ejecuta al inicio de cada sprint
9. Historial de validaciones se mantiene para ver evolucion
10. Reportar al Architect Agent, no al equipo general (evitar confusion)

## Ejemplo de Uso
```
1. Obtener todas las decisiones vigentes via context_manager
2. Para cada decision, obtener contexto original
3. Obtener metricas actuales via metrics_calculator
4. Comparar contexto original vs actual
5. Buscar evidencia contraria en datos de ejecucion
6. Verificar dependencias entre decisiones
7. Compilar reporte
8. Publicar a Architect Agent via message_bus
```
