# Skill: Retrospective

## Descripcion
Generacion de retrospectivas de sprint enfocadas en el rendimiento de la
fabrica de agentes. No es la retrospectiva del producto — es la retro de
como funcionaron los agentes como equipo.

## Responsabilidades
- Compilar metricas de rendimiento de todos los agentes del sprint
- Identificar que funciono bien y que no
- Extraer learnings del sprint
- Generar action items concretos para el proximo sprint
- Medir efectividad de action items del sprint anterior

## Estructura de la Retrospectiva

### 1. Sprint Scorecard
Metricas clave del sprint comparadas con el anterior:
```
| Metrica                    | S04    | S05    | Delta  |
|----------------------------|--------|--------|--------|
| Tasks Completed            | 142    | 158    | +11.3% |
| Tasks Failed               | 18     | 12     | -33.3% |
| Avg Task Duration          | 4.2min | 3.8min | -9.5%  |
| Agent Error Rate           | 11.2%  | 7.6%   | -3.6pp |
| Retrabajo Rate             | 15%    | 10%    | -5pp   |
| Message Bus Throughput     | 2400   | 2800   | +16.7% |
| Blocking Events            | 8      | 5      | -37.5% |
```

### 2. What Went Well
Items con evidencia cuantitativa:
- "Agent_017 (Test Automation) redujo su error rate de 15% a 4% despues
  de la mejora de skill SREF-035" (verificable en metricas)
- "La comunicacion entre agent_006 y agent_019 mejoro: zero bloqueos
  por migraciones invalidas" (vs 3 en S04)

### 3. What Went Wrong
Items con root cause y impacto:
- "Agent_023 (Security) consumio max_iter en 8 de 20 escaneos (40%).
  Root cause: scope demasiado amplio por task. Impacto: 12 horas de
  re-ejecucion"
- "3 cascading errors originados en agent_019 que afectaron a agent_006
  y agent_017. Root cause: migracion con FK invalida"

### 4. What We Learned
Insights nuevos sobre el sistema:
- "Los agentes de layer_09 (control) generan 60% del trafico del message bus
  pero solo 20% de los errores — son los mas estables"
- "Reducir max_iter no siempre es bueno: agent_022 con max_iter=6 falla mas
  que con max_iter=8 en tareas complejas de drift analysis"

### 5. Action Items
Acciones concretas con owner y deadline:
- "[HIGH] Refinar skill de agent_023 para limitar scope por scan (owner: learning_agent, deadline: S06 day 1)"
- "[MEDIUM] Agregar health check entre agent_019 y agent_006 (owner: architect, deadline: S06 day 3)"

## Input
```yaml
retrospective_request:
  sprint_id: "S05"
  previous_sprint: "S04"
  include_action_item_review: true  # revisar action items del sprint anterior
```

## Output
```json
{
  "retrospective": {
    "sprint": "S05",
    "generated_at": "2026-03-16T10:00:00Z",
    "scorecard": { "tasks_completed": 158, "error_rate": 7.6, "etc": "..." },
    "went_well": [
      { "item": "...", "evidence": "...", "data": "..." }
    ],
    "went_wrong": [
      { "item": "...", "root_cause": "...", "impact_hours": 12 }
    ],
    "learned": [
      { "insight": "...", "evidence": "...", "actionable": true }
    ],
    "action_items": [
      { "id": "AI-S06-001", "description": "...", "priority": "high", "owner": "...", "deadline": "..." }
    ],
    "previous_action_items_review": [
      { "id": "AI-S05-001", "status": "completed", "effective": true, "evidence": "..." },
      { "id": "AI-S05-003", "status": "not_completed", "reason": "..." }
    ],
    "continuous_improvement_score": 72
  }
}
```

## Reglas
1. Cada "went well" y "went wrong" debe tener datos cuantitativos
2. "What we learned" solo incluye insights accionables (no observaciones vacias)
3. Action items deben tener owner, deadline y criterio de exito
4. Maximo 5 action items (focalizacion > cantidad)
5. Siempre revisar action items del sprint anterior (accountability)
6. Improvement score = (went_well_items / total_items) * 100
7. Si improvement score < 50 por 2 sprints: escalar a humano
8. Retro se genera automaticamente al cierre de sprint
9. Retro se publica via message_bus a todos los agentes y al PM
10. Historico de retros se almacena para analisis de tendencias

## Continuous Improvement Score
```
Score = weighted average of:
  - Error rate improvement: 30%
  - Task throughput improvement: 20%
  - Retrabajo rate improvement: 20%
  - Action items completion rate: 15%
  - Blocking events reduction: 15%

Interpretation:
  80-100: Excelente mejora continua
  60-79:  Mejora moderada, mantener ritmo
  40-59:  Mejora lenta, revisar approach
  <40:    No hay mejora, escalar a humano
```

## Ejemplo de Uso
```
1. Obtener metricas del sprint actual via metrics_calculator
2. Obtener metricas del sprint anterior via context_manager
3. Calcular deltas y scorecard
4. Identificar went_well (metricas que mejoraron)
5. Identificar went_wrong (metricas que empeoraron)
6. Extraer learnings de patrones detectados
7. Formular action items priorizados
8. Revisar action items del sprint anterior
9. Calcular improvement score
10. Publicar retrospectiva
```
