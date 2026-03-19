# Skill: Pattern Analysis

## Descripcion
Deteccion y analisis de patrones recurrentes en el comportamiento de los
agentes de la fabrica. Identifica errores sistematicos, cuellos de botella,
y correlaciones entre eventos de distintos agentes.

## Responsabilidades
- Recolectar datos de ejecucion de todos los agentes
- Identificar patrones recurrentes (errores, timeouts, rechazos)
- Calcular frecuencia, impacto y tendencia de cada patron
- Detectar correlaciones entre eventos de distintos agentes
- Clasificar patrones por tipo y severidad

## Tipos de Patrones

### Error Patterns
| Patron | Deteccion | Impacto |
|--------|-----------|---------|
| Recurring Failure | Mismo error >3 veces en sprint | Alto: retrabajos |
| Cascading Error | Error en A causa error en B | Critico: efecto domino |
| Timeout Pattern | Agente consume max_iter frecuentemente | Medio: ineficiencia |
| Retry Storm | Agente re-intenta la misma tarea >5 veces | Alto: desperdicio |

### Bottleneck Patterns
| Patron | Deteccion | Impacto |
|--------|-----------|---------|
| Queue Buildup | >10 mensajes pending para un agente | Alto: delay |
| Serial Bottleneck | Un agente bloquea a >3 otros | Critico: throughput |
| Starvation | Agente idle mientras hay tareas pending | Medio: infrautilizacion |
| Resource Contention | >2 agentes compiten por mismo recurso | Alto: deadlocks |

### Communication Patterns
| Patron | Deteccion | Impacto |
|--------|-----------|---------|
| Chatty Communication | >20 mensajes entre par de agentes por tarea | Bajo: overhead |
| Lost Messages | Mensajes sin ACK >2% del total | Alto: datos perdidos |
| Circular Messages | A->B->C->A en mismo tema | Medio: decision loop |
| Broadcast Storm | Un agente envia >10 mensajes simultaneos | Medio: congestion |

## Input
```yaml
pattern_analysis_request:
  sprint_id: "S05"
  data_sources:
    - "execution_logs"
    - "error_logs"
    - "message_bus_logs"
    - "metrics_history"
  lookback_sprints: 3
  min_frequency: 2  # minimo 2 ocurrencias para ser patron
```

## Output
```json
{
  "pattern_analysis": {
    "sprint": "S05",
    "events_analyzed": 5400,
    "patterns_found": 8,
    "patterns": [
      {
        "id": "PAT-023",
        "type": "recurring_failure",
        "description": "agent_006_backend fails on async handler generation 40% of the time",
        "frequency": 12,
        "first_seen": "S03",
        "trend": "stable",
        "affected_agents": ["agent_006"],
        "downstream_impact": ["agent_017 must re-test", "agent_021 re-reviews"],
        "estimated_time_wasted_hours": 8,
        "root_cause_hypothesis": "Backstory lacks async/await pattern examples",
        "confidence": 0.85
      }
    ],
    "correlations": [
      {
        "event_a": "agent_019 blocks migration",
        "event_b": "agent_006 timeout on dependent task",
        "correlation": 0.92,
        "lag": "avg 2 hours"
      }
    ]
  }
}
```

## Reglas
1. Minimo 2 ocurrencias para clasificar como patron (no es patron si pasa una vez)
2. Correlacion no implica causalidad — marcar como hipotesis, no como hecho
3. Confidence score obligatorio para cada root cause hypothesis (0.0 a 1.0)
4. Comparar con sprints anteriores para determinar si patron es nuevo o recurrente
5. Cuantificar impacto en horas perdidas (no solo contar ocurrencias)
6. No incluir eventos de agentes en modo debug/testing
7. Patrones resueltos en sprint anterior verificar si reaparecen
8. Priorizar patrones con impacto > 4 horas/sprint
9. Correlaciones con r < 0.7 no se reportan (insuficiente evidencia)
10. Datos se anonomizan antes de publicar (no exponer datos de usuario)

## Ejemplo de Uso
```
1. Obtener logs de todos los agentes via context_manager
2. Parsear y estructurar eventos (timestamp, agent, type, result)
3. Agrupar eventos similares
4. Calcular frecuencias y detectar recurrencias
5. Buscar correlaciones entre pares de agentes
6. Estimar impacto de cada patron
7. Formular hipotesis de root cause
8. Compilar reporte
9. Publicar via message_bus
```
