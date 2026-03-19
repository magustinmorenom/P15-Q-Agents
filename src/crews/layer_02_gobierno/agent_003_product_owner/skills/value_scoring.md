# Skill: Value Scoring

## Descripcion
Evaluacion cuantitativa del valor de cada item del backlog. Combina multiples
dimensiones para producir un score unico que facilita la priorizacion
objetiva y reduce el sesgo en la toma de decisiones.

## Dimensiones de Valor

### 1. Revenue Impact (Impacto en Ingresos)
- **Directo**: Funcionalidad que genera revenue (ej: nuevo canal de venta)
- **Indirecto**: Funcionalidad que reduce costos (ej: automatizacion)
- **Habilitador**: Funcionalidad que habilita futuro revenue (ej: API publica)
- Escala: 0 (sin impacto) a 10 (critico para revenue)

### 2. User Impact (Impacto en Usuarios)
- **Alcance**: Cuantos usuarios afecta (% de la base)
- **Frecuencia**: Con que frecuencia usan la funcionalidad
- **Severidad**: Cuanto les duele no tenerla
- Formula: (Alcance * 0.3 + Frecuencia * 0.3 + Severidad * 0.4) * 10

### 3. Strategic Alignment (Alineacion Estrategica)
- Cuanto contribuye al roadmap de largo plazo
- Si esta alineado con los OKRs del quarter
- Si habilita o bloquea otros items estrategicos
- Escala: 0 (no alineado) a 10 (core de la estrategia)

### 4. Technical Debt Reduction (Reduccion de Deuda Tecnica)
- Si resuelve deuda tecnica existente
- Si previene acumulacion de deuda futura
- Evaluado por el CTO (agent_005)
- Escala: 0 (no aplica) a 10 (elimina deuda critica)

## Calculo del Value Score
```
value_score = (
    revenue_impact * 0.35 +
    user_impact * 0.30 +
    strategic_alignment * 0.20 +
    tech_debt_reduction * 0.15
)
```

## Diferencia con WSJF
- **Value Score**: Evalua solo el VALOR del item (que tan importante es)
- **WSJF**: Combina valor con urgencia y tamano para decidir ORDEN de ejecucion
- El Value Score alimenta la dimension "Business Value" del WSJF

## Proceso de Scoring
```
1. PO evalua Revenue Impact y User Impact
2. PO evalua Strategic Alignment contra roadmap
3. CTO evalua Technical Debt Reduction
4. Se calcula value_score ponderado
5. Score se registra en el backlog item
6. Se usa como input para WSJF (dimension Business Value)
```

## Output
```json
{
  "item_id": "US-042",
  "scores": {
    "revenue_impact": 7,
    "user_impact": 8.5,
    "strategic_alignment": 6,
    "tech_debt_reduction": 3
  },
  "value_score": 6.6,
  "justification": {
    "revenue_impact": "Login con 2FA habilita onboarding enterprise (tier pago)",
    "user_impact": "Afecta 100% de usuarios, uso diario, critico para seguridad",
    "strategic_alignment": "Alineado con objetivo Q2 de seguridad enterprise",
    "tech_debt_reduction": "Reemplaza auth legacy parcialmente"
  }
}
```

## Reglas
1. Todo item debe tener value_score antes de entrar a scoring WSJF
2. Scores se re-evaluan si cambian los OKRs del quarter
3. Items con value_score < 2.0 van al icebox (no al backlog activo)
4. La justificacion es obligatoria para cada dimension
5. Si dos evaluadores discrepan > 3 puntos en una dimension, requiere discusion

## Metricas de Exito
- 100% de items en backlog activo tienen value_score
- Correlacion > 0.7 entre value_score y satisfaccion de stakeholders
- Re-evaluacion completada en < 48h ante cambio de OKRs
