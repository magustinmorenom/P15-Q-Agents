# Skill: Risk Management

## Descripcion
Identificacion, clasificacion, y mitigacion sistematica de riesgos del
proyecto. Usa una matriz de probabilidad x impacto para priorizar y
define estrategias de respuesta proporcionales al riesgo.

## Matriz de Riesgo

### Probabilidad (1-5)
- 1: Raro (< 10% chance)
- 2: Poco probable (10-30%)
- 3: Posible (30-50%)
- 4: Probable (50-70%)
- 5: Casi seguro (> 70%)

### Impacto (1-5)
- 1: Insignificante (retraso < 1 dia)
- 2: Menor (retraso 1-3 dias)
- 3: Moderado (retraso 3-5 dias, re-work)
- 4: Mayor (sprint goal en riesgo)
- 5: Catastrofico (multiples sprints afectados, perdida de datos)

### Risk Score = Probabilidad x Impacto
```
         Impact ->  1    2    3    4    5
Prob 5          |  5   10   15   20   25
Prob 4          |  4    8   12   16   20
Prob 3          |  3    6    9   12   15
Prob 2          |  2    4    6    8   10
Prob 1          |  1    2    3    4    5
```

## Estrategias de Respuesta
```
Score 1-6:   ACCEPT    -> Monitorear, no tomar accion preventiva
Score 7-12:  MITIGATE  -> Plan de mitigacion con responsable y deadline
Score 13-20: AVOID     -> Cambiar el plan para eliminar el riesgo
Score 21-25: ESCALATE  -> Escalar al PO y CTO, posible cambio de scope
```

## Categorias de Riesgo
1. **Tecnico**: Tecnologia nueva, complejidad subestimada, integracion dificil
2. **Recurso**: Agente sobrecargado, agente en error frecuente, capacidad
3. **Dependencia**: Dependency externa, API de terceros, aprobaciones
4. **Externo**: Cambio de requerimiento, deadline externo, regulacion

## Fuentes de Riesgo
- Alertas de Mission Control (agent_001)
- Bloqueos reportados por Orchestrator (agent_002)
- Gaps detectados por Gap Detection (agent_009)
- Deuda tecnica identificada por CTO (agent_005)
- Metricas de velocity (desviaciones)

## Risk Register
```json
{
  "risk_id": "RSK-015",
  "title": "API de pagos no disponible para integracion",
  "category": "dependencia",
  "probability": 3,
  "impact": 4,
  "risk_score": 12,
  "strategy": "MITIGATE",
  "mitigation": "Implementar con mock API, integracion real en sprint+1",
  "owner": "agent_002",
  "deadline": "2026-03-18",
  "status": "active",
  "created": "2026-03-12",
  "last_review": "2026-03-16"
}
```

## Reglas
1. Todo riesgo con score >= 7 debe tener plan de mitigacion en 24h
2. Revisar risk register al inicio y cierre de cada sprint
3. Riesgos materializados se convierten en issues y se asignan inmediatamente
4. Riesgos cerrados permanecen en el registro para referencia historica
5. Maximo 20 riesgos activos — si hay mas, agrupar los relacionados

## Metricas de Exito
- 100% de riesgos score >= 7 con plan de mitigacion
- > 70% de riesgos mitigados antes de materializarse
- Risk register revisado al menos 2 veces por sprint
