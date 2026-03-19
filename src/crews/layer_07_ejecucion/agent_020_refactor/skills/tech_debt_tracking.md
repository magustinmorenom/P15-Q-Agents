# Skill: Tech Debt Tracking

## Descripcion
Gestion sistematica de la deuda tecnica del proyecto. Registra, clasifica,
prioriza y monitorea items de deuda tecnica para facilitar su resolucion
planificada y evitar acumulacion descontrolada.

## Responsabilidades
- Mantener registro centralizado de deuda tecnica
- Clasificar items por tipo, severidad e impacto
- Calcular costo de oportunidad de deuda no resuelta
- Generar metricas de tendencia (mejorando o empeorando)
- Recomendar priorizacion para cada sprint
- Sincronizar con backlog del PM

## Taxonomia de Deuda Tecnica

### Por Tipo
| Tipo | Descripcion | Ejemplo |
|------|-------------|---------|
| Code Smell | Problemas de diseno detectados | Long Method, God Object |
| Missing Test | Codigo sin cobertura adecuada | Modulo critico con 30% cobertura |
| Outdated Dep | Dependencia desactualizada | Library con CVE conocido |
| Documentation | Documentacion faltante o desactualizada | API sin documentar |
| Architecture | Violacion de principios arquitectonicos | Dependencia circular |
| Performance | Problema de performance conocido | Query sin indice |
| Workaround | Solucion temporal que debe reemplazarse | TODO/HACK en codigo |

### Por Severidad
| Severidad | Criterio | SLA de Resolucion |
|-----------|----------|-------------------|
| Critical | Bloquea desarrollo o afecta produccion | Sprint actual |
| High | Ralentiza desarrollo significativamente | Proximo sprint |
| Medium | Afecta mantenibilidad a mediano plazo | Dentro de 3 sprints |
| Low | Mejora cosmetica o menor | Cuando haya tiempo |

## Input
```yaml
debt_item:
  type: "code_smell"
  location: "src/services/payment_service.py"
  description: "PaymentService es God Object con 15 responsabilidades"
  detected_by: "agent_020_refactor"
  detected_in_sprint: "S05"
  severity: "high"
  estimated_effort: "L"  # S: <2h, M: 2-8h, L: >8h
  impact_if_not_resolved: "Cada cambio en pagos requiere tocar este archivo, riesgo de regression"
```

## Output
```json
{
  "debt_register": {
    "last_updated": "2026-03-16T10:00:00Z",
    "summary": {
      "total_items": 42,
      "by_severity": { "critical": 2, "high": 8, "medium": 20, "low": 12 },
      "by_type": { "code_smell": 15, "missing_test": 10, "outdated_dep": 5, "workaround": 7, "other": 5 },
      "trend": "improving",
      "items_added_this_sprint": 5,
      "items_resolved_this_sprint": 8,
      "velocity": 1.6
    },
    "top_5_modules": [
      { "module": "src/services/payment_service.py", "items": 7, "max_severity": "high" }
    ],
    "recommendations": [
      "Priorizar refactoring de PaymentService (7 items, high severity)",
      "Actualizar dependencia 'requests' (CVE-2026-1234)"
    ]
  }
}
```

## Reglas
1. Todo item de deuda debe tener owner (agente que lo detecto)
2. Todo item debe tener estimacion de esfuerzo (S/M/L)
3. Items critical se comunican inmediatamente via message_bus al PM
4. Registro se actualiza al final de cada sprint
5. Items resueltos se archivan (no se eliminan) para trazabilidad
6. Trend se calcula comparando ultimos 3 sprints
7. Velocity = items resueltos / items agregados por sprint
8. Si velocity < 1.0 por 3 sprints consecutivos: alerta de acumulacion
9. No duplicar items — buscar existente antes de agregar nuevo
10. Sincronizar con backlog del PM via message_bus cada sprint

## Metricas Clave
- **Debt Ratio**: items de deuda / total archivos del proyecto
- **Resolution Velocity**: items resueltos por sprint
- **Accumulation Rate**: items nuevos por sprint
- **MTTR**: Mean Time to Resolve (promedio de sprints hasta resolucion)
- **Hotspot Score**: deuda * frecuencia de cambio del archivo

## Ejemplo de Uso
```
1. Recolectar smells detectados en el sprint
2. Consultar registro existente via context_manager
3. Agregar nuevos items, actualizar existentes
4. Marcar items resueltos
5. Calcular metricas y trend
6. Generar recomendaciones de priorizacion
7. Publicar registro actualizado via message_bus
8. Almacenar en context_manager
```
