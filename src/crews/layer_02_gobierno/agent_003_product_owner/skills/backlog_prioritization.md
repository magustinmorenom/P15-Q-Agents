# Skill: Backlog Prioritization

## Descripcion
Priorizacion del backlog de producto usando el framework WSJF (Weighted
Shortest Job First) de SAFe. Cada historia recibe un score numerico basado
en valor de negocio, criticidad temporal, y reduccion de riesgo, dividido
por el tamano del trabajo.

## Framework WSJF

### Formula
```
WSJF = (Business Value + Time Criticality + Risk Reduction) / Job Size
```

### Dimensiones de Evaluacion

**Business Value (1-10)**
- 1-3: Nice to have, no impacta revenue ni retencio
- 4-6: Mejora experiencia o eficiencia operativa
- 7-9: Impacto directo en revenue o retencio
- 10: Critico para el negocio, sin esto no se puede operar

**Time Criticality (1-10)**
- 1-3: Sin deadline externo, puede esperar semanas
- 4-6: Deberia hacerse en este quarter
- 7-9: Comprometido para este sprint/release
- 10: Deadline externo inamovible (regulatorio, contractual)

**Risk Reduction / Opportunity Enablement (1-10)**
- 1-3: No reduce riesgo ni habilita oportunidades
- 4-6: Reduce riesgo tecnico menor
- 7-9: Desbloquea funcionalidad critica para otras historias
- 10: Elimina riesgo mayor o habilita oportunidad unica

**Job Size (1-10)**
- 1-2: Trivial (< 2 horas de trabajo de agentes)
- 3-4: Pequeno (medio dia)
- 5-6: Mediano (1-2 dias)
- 7-8: Grande (3-5 dias)
- 9-10: Epico (necesita descomposicion antes de priorizar)

## Reglas de Priorizacion
1. Stories con Job Size >= 9 deben descomponerse antes de priorizar
2. WSJF se recalcula al inicio de cada sprint y ante cambios del roadmap
3. Empate de WSJF: priorizar la que desbloquea mas dependientes
4. Segundo empate: priorizar la de menor Job Size (rapida de completar)
5. Bugs P0/P1 van al frente del backlog sin scoring WSJF

## Output Esperado
```
| Ranking | Story ID | Title            | BV | TC | RR | Size | WSJF |
|---------|----------|------------------|----|----|----|------|------|
| 1       | US-042   | Login con 2FA    | 8  | 9  | 7  | 4    | 6.0  |
| 2       | US-018   | Dashboard admin  | 7  | 6  | 5  | 3    | 6.0  |
| 3       | US-055   | Export CSV       | 5  | 3  | 2  | 2    | 5.0  |
```

## Metricas de Exito
- 100% de historias con score WSJF antes de asignacion
- Justificacion documentada para cada dimension
- Backlog re-priorizado publicado al Orchestrator en < 5 minutos
