# Skill: Architecture Decision Records (ADRs)

## Descripcion
Documentacion formal de decisiones arquitectonicas usando el formato ADR.
Cada decision tecnica significativa se registra con contexto, opciones
evaluadas, criterios ponderados, y consecuencias.

## Formato ADR
```markdown
# ADR-NNN: [Titulo conciso de la decision]

**Fecha**: YYYY-MM-DD
**Estado**: proposed | accepted | deprecated | superseded
**Supersede**: ADR-XXX (si aplica)

## Contexto
[Por que necesitamos tomar esta decision. Que problema estamos resolviendo.]

## Opciones Evaluadas

### Opcion A: [Nombre]
[Descripcion breve]

### Opcion B: [Nombre]
[Descripcion breve]

## Criterios de Evaluacion

| Criterio        | Peso | Opcion A | Opcion B |
|-----------------|------|----------|----------|
| Performance     | 25%  | 8/10     | 6/10     |
| Mantenibilidad  | 20%  | 7/10     | 9/10     |
| Ecosistema      | 20%  | 9/10     | 7/10     |
| Curva aprendiz. | 15%  | 6/10     | 8/10     |
| Costo           | 10%  | 8/10     | 9/10     |
| Seguridad       | 10%  | 7/10     | 7/10     |
| **TOTAL**       |      | **7.55** | **7.45** |

## Decision
[Opcion elegida y justificacion]

## Consecuencias

### Positivas
- [Beneficio 1]

### Negativas
- [Trade-off 1]

### Riesgos Aceptados
- [Riesgo que asumimos conscientemente]

## Componentes Afectados
- [Lista de agentes/modulos que deben implementar esta decision]
```

## Cuando Crear un ADR
1. Eleccion de tecnologia o framework
2. Patron arquitectonico nuevo o cambio de patron
3. Decision de seguridad que afecta a todo el sistema
4. Cambio de infraestructura significativo
5. Cualquier decision que 2+ agentes necesiten respetar

## Cuando NO Crear un ADR
- Decisiones locales a un solo archivo
- Bug fixes
- Refactors que no cambian la API publica

## Ciclo de Vida
```
proposed -> accepted -> [deprecated | superseded]
```
- **proposed**: Decision propuesta, en revision
- **accepted**: Decision aprobada, vigente
- **deprecated**: Decision ya no aplica (contexto cambio)
- **superseded**: Reemplazada por otro ADR (referenciar cual)

## Reglas
1. Todo ADR debe tener minimo 2 opciones evaluadas
2. Los criterios deben sumar 100% de peso
3. Cada score debe tener justificacion (no score arbitrario)
4. Un ADR accepted no se modifica — se crea uno nuevo que lo supersede
5. ADRs guardados en context/decisions/ con naming ADR-NNN.md

## Metricas de Exito
- 100% de decisiones arquitectonicas documentadas en ADR
- 0 decisiones tomadas sin evaluacion de al menos 2 opciones
- ADRs revisados por Solution Architect antes de accepted
