# Skill: Consistency Report

## Descripcion
Generacion de reportes consolidados de consistencia visual que combinan
deteccion de regresiones, auditoria de design system, y metricas de
cumplimiento. El reporte es la herramienta principal para comunicar
el estado de la calidad visual al equipo.

## Responsabilidades
- Compilar datos de regresiones y auditoria
- Calcular score de consistencia ponderado
- Identificar tendencias (mejorando, estable, degradando)
- Generar recomendaciones priorizadas
- Publicar al dashboard y notificar stakeholders

## Estructura del Reporte
```yaml
consistency_report:
  id: "CR-2026-S05-001"
  sprint: "sprint-05"
  generated_at: "2026-03-16T16:00:00Z"

  executive_summary: >
    La consistencia visual del sistema se encuentra en 87/100, una mejora
    de 3 puntos respecto al sprint anterior. Se detectaron 2 regresiones
    menores en el modulo de pagos que requieren correccion. El design
    system compliance es del 94%. No hay bloqueos activos.

  scores:
    overall: 87
    regression_free: 92
    design_system_compliance: 94
    accessibility: 88
    component_coverage: 85

  trend: "improving"
  trend_detail: "+3 puntos vs sprint-04 (84 → 87)"

  active_blocks: []

  regressions:
    critical: 0
    high: 1
    medium: 1
    low: 3

  top_issues:
    - severity: "high"
      component: "PaymentForm"
      issue: "Boton submit perdio estado disabled durante procesamiento"
      action: "Restaurar estado disabled en CS-055"

    - severity: "medium"
      component: "DataTable"
      issue: "Header font-weight cambio de semibold a regular"
      action: "Verificar spec CS-033 y corregir implementacion"

  recommendations:
    - priority: 1
      action: "Corregir estado disabled del PaymentForm submit button"
      assigned_to: "code_generator"
      deadline: "sprint-05 day 3"

    - priority: 2
      action: "Actualizar DataTable header font-weight"
      assigned_to: "code_generator"
      deadline: "sprint-05 day 5"
```

## Calculo del Score de Consistencia
```
overall_score = (
  regression_free_score * 0.35 +
  design_system_compliance * 0.30 +
  accessibility_score * 0.20 +
  component_coverage * 0.15
)
```

### Sub-scores
- **regression_free**: 100 - (critical*20 + high*10 + medium*5 + low*1)
- **design_system_compliance**: de la auditoria de design system
- **accessibility_score**: basado en WCAG AA compliance
- **component_coverage**: % de componentes con spec CS-NNN

## Reglas de Notificacion
| Score    | Accion                                              |
|----------|-----------------------------------------------------|
| >= 90    | Publicar al dashboard (info)                        |
| 80-89    | Notificar al UI Agent (warning)                     |
| 70-79    | Notificar al UI Agent + PM (action required)        |
| < 70     | Notificar a todos + bloqueo general (critical)      |

## Frecuencia de Reporte
- Automatico: despues de cada delivery del UI Agent o Code Generator
- Programado: al final de cada sprint (reporte de sprint)
- On-demand: cuando el PM o PO lo solicita

## Historico y Tendencias
Mantener reportes de los ultimos 10 sprints para analisis de tendencias.
Graficar:
- Score overall por sprint
- Numero de regresiones por sprint
- Design system compliance por sprint
- Tiempo promedio de correccion de regresiones

## Reglas
1. El reporte es factual — no minimizar ni exagerar problemas
2. Cada issue tiene una accion concreta y un responsable
3. Si el score baja >5 puntos entre sprints, escalar al CTO
4. El reporte es publico para todos los agentes (transparencia)
5. Recomendaciones priorizadas: criticidad primero, esfuerzo segundo
6. Incluir siempre la comparacion vs sprint anterior
7. El reporte es inmutable una vez publicado (no editar retroactivamente)
