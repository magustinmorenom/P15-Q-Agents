# Skill: Plan vs Reality

## Descripcion
Comparacion sistematica entre lo planificado y lo construido en un proyecto.
Cuantifica desvios en 5 dimensiones (scope, timeline, arquitectura, stack,
equipo) y genera un reporte objetivo con datos, no opiniones.

## Responsabilidades
- Obtener snapshots del plan original y del estado actual
- Calcular deltas por dimension con metricas cuantitativas
- Determinar si el desvio es aceptable, preocupante o critico
- Generar proyecciones basadas en velocity actual
- Producir reporte ejecutivo con semaforos y recomendaciones

## Las 5 Dimensiones

### 1. Scope
| Metrica | Como se mide | Umbral |
|---------|-------------|--------|
| Completion Rate | stories_done / stories_planned | GREEN >80%, YELLOW >60%, RED <60% |
| Story Points Burned | sp_done / sp_planned | GREEN >75%, YELLOW >50%, RED <50% |
| Features Delivered | features_done / features_committed | GREEN >90%, YELLOW >70%, RED <70% |

### 2. Timeline
| Metrica | Como se mide | Umbral |
|---------|-------------|--------|
| Milestone Accuracy | milestones_on_time / total_milestones | GREEN >80%, YELLOW >60%, RED <60% |
| Sprint Velocity | actual_velocity / planned_velocity | GREEN >85%, YELLOW >65%, RED <65% |
| Projected Delay | dias_proyectados - dias_planificados | GREEN <3d, YELLOW <10d, RED >10d |

### 3. Arquitectura
| Metrica | Como se mide | Umbral |
|---------|-------------|--------|
| Governance Score | score del governance report | GREEN >85, YELLOW >65, RED <65 |
| ADR Compliance | adrs_compliant / adrs_total | GREEN >95%, YELLOW >80%, RED <80% |
| Boundary Health | violations encontradas | GREEN 0, YELLOW <3, RED >3 |

### 4. Stack
| Metrica | Como se mide | Umbral |
|---------|-------------|--------|
| Approved Tech Rate | approved_deps / total_deps | GREEN >95%, YELLOW >85%, RED <85% |
| Security Posture | CVEs abiertas | GREEN 0, YELLOW <3 medium, RED any high |
| Freshness | deps_up_to_date / total_deps | GREEN >80%, YELLOW >60%, RED <60% |

### 5. Equipo/Agentes
| Metrica | Como se mide | Umbral |
|---------|-------------|--------|
| Agent Coverage | agents_active / agents_planned | GREEN >90%, YELLOW >70%, RED <70% |
| Skill Coverage | skills_implemented / skills_defined | GREEN >85%, YELLOW >65%, RED <65% |
| Error Rate | errors / total_executions | GREEN <5%, YELLOW <15%, RED >15% |

## Input
```yaml
plan_vs_reality_request:
  plan_snapshot: "sprint_S05_planning"
  current_date: "2026-03-16"
  dimensions: ["scope", "timeline", "architecture", "stack", "team"]
```

## Output
```json
{
  "drift_report": {
    "overall_score": 78,
    "overall_status": "YELLOW",
    "dimensions": {
      "scope": { "score": 82, "status": "YELLOW", "key_metric": "72% stories completed vs 85% expected" },
      "timeline": { "score": 70, "status": "YELLOW", "key_metric": "5 days behind schedule" },
      "architecture": { "score": 90, "status": "GREEN", "key_metric": "1 boundary violation" },
      "stack": { "score": 75, "status": "YELLOW", "key_metric": "2 deps with medium CVEs" },
      "team": { "score": 85, "status": "GREEN", "key_metric": "25/27 agents active" }
    },
    "projection": "At current velocity, delivery will be 8 days late",
    "recommendations": ["Reduce scope by 2 stories to meet deadline", "Fix CVEs in next sprint"]
  }
}
```

## Reglas
1. Siempre comparar contra el plan original, no contra planes revisados
2. Si hay plan revisado, reportar desvio de AMBOS (original y revisado)
3. Nunca alterar datos — reportar lo que es, no lo que se quisiera
4. Proyecciones basadas en ultimos 3 sprints de velocity (no el mejor sprint)
5. Score overall es promedio ponderado (timeline y scope pesan doble)
6. Recomendaciones deben ser accionables y con trade-offs explicitos
7. Reporte se archiva en context_manager para trending historico
8. Si alguna dimension pasa a RED, notificar inmediatamente via message_bus

## Ejemplo de Uso
```
1. Obtener plan original via context_manager
2. Obtener estado actual via context_manager y metrics_calculator
3. Calcular deltas por dimension
4. Calcular scores y semaforos
5. Generar proyecciones
6. Formular recomendaciones
7. Publicar reporte
```
