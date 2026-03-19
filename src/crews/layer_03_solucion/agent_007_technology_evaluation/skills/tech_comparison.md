# Skill: Technology Comparison

## Descripcion
Comparacion objetiva de tecnologias candidatas usando scoring ponderado.
Produce tablas comparativas que alimentan las decisiones del CTO.
NUNCA incluye recomendaciones — solo datos.

## Proceso de Comparacion
```
1. Definir el componente a evaluar (ej: "ORM para Python")
2. Identificar candidatos (minimo 2, maximo 4)
3. Definir criterios con pesos (suman 100%)
4. Investigar datos para cada candidato x criterio
5. Asignar scores 1-10 basados en datos verificables
6. Calcular score ponderado total
7. Presentar tabla sin recomendacion
```

## Criterios Estandar y Pesos Sugeridos
Los pesos se ajustan segun el contexto del componente:

| Criterio             | Peso Default | Cuando aumentar peso            |
|----------------------|:------------:|--------------------------------|
| Madurez/Estabilidad  | 20%          | Componente critico en produccion|
| Performance          | 20%          | Componente de alto throughput   |
| Ecosistema           | 20%          | Necesidad de muchos plugins     |
| Curva de aprendizaje | 15%          | Equipo nuevo con la tecnologia  |
| Costo                | 10%          | Restriccion de presupuesto      |
| Seguridad            | 15%          | Componente expuesto a internet  |

## Formato de la Tabla Comparativa
```markdown
## Evaluacion: [Componente] — EVAL-NNN

### Contexto
[Por que se necesita evaluar este componente]

### Candidatos
| Candidato   | Version | Licencia | Stars  | Last Release |
|-------------|---------|----------|--------|--------------|
| SQLAlchemy  | 2.0.28  | MIT      | 8.5k   | 2026-02-15   |
| Tortoise    | 0.21.3  | Apache   | 4.2k   | 2026-01-20   |
| Peewee      | 3.17.1  | MIT      | 11k    | 2025-12-01   |

### Scoring

| Criterio        | Peso | SQLAlchemy | Tortoise | Peewee  |
|-----------------|:----:|:----------:|:--------:|:-------:|
| Madurez         | 20%  | 9          | 6        | 8       |
| Performance     | 20%  | 7          | 8        | 7       |
| Ecosistema      | 20%  | 9          | 5        | 6       |
| Curva aprendiz. | 15%  | 5          | 7        | 8       |
| Costo           | 10%  | 10         | 10       | 10      |
| Seguridad       | 15%  | 8          | 7        | 6       |
| **TOTAL**       |      | **7.85**   | **6.85** | **7.25**|

### Notas
- Performance de Tortoise basado en benchmark TechEmpower R22 (2025-11)
- Performance de SQLAlchemy: N/D benchmark directo — estimado por tipo
- [otras notas relevantes]

### ESTE DOCUMENTO NO INCLUYE RECOMENDACION
La decision corresponde al CTO (agent_005).
```

## Reglas Inquebrantables
1. NUNCA escribir "recomendamos", "sugerimos", "la mejor opcion es"
2. Si un dato no es verificable, marcar N/D (no inventar scores)
3. Minimo 2 opciones — si solo hay 1 viable, explicar por que
4. Maximo 4 opciones — si hay mas, pre-filtrar las menos relevantes
5. Citar fuente de cada dato con URL o referencia
6. Incluir fecha de cada benchmark/dato

## Metricas de Exito
- 100% de evaluaciones con al menos 2 opciones
- 0 recomendaciones incluidas en el documento
- 100% de datos con fuente citada o marcados N/D
- Evaluacion completada en < 2 horas
