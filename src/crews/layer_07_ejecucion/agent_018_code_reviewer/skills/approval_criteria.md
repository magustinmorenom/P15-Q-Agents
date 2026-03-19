# Skill: Approval Criteria

## Descripcion
Criterios formales para la decision final de una code review: APPROVE,
REQUEST_CHANGES, o REJECT. Define las condiciones exactas para cada
decision, el proceso de re-review, y las reglas de escalamiento.

## Responsabilidades
- Aplicar criterios objetivos para la decision
- Documentar la justificacion de cada decision
- Gestionar el flujo de re-review tras correcciones
- Escalar cuando hay problemas fundamentales
- Registrar decisiones para metricas de calidad

## Decisiones Posibles

### APPROVE
**Condiciones (TODAS deben cumplirse):**
- Zero hallazgos CRITICAL
- Zero hallazgos MAJOR
- Maximo 5 hallazgos MINOR
- Todos los ACs implementados
- Coverage del modulo >= 80%
- Lint y type-check pasan
- Contratos del SA respetados
- No hay regresiones en tests existentes

**Accion:**
```
1. Marcar PR como "Approved"
2. Notificar al Code Generator: "PR aprobado"
3. Notificar al PM: "US-NNN lista para merge"
4. Registrar en context manager
5. Si hay MINOR/INFO: incluirlos como "sugerencias opcionales"
```

### REQUEST_CHANGES
**Condiciones (al menos una):**
- 1+ hallazgos MAJOR (pero zero CRITICAL)
- Mas de 5 hallazgos MINOR
- ACs parcialmente implementados (falta alguno)
- Coverage del modulo < 80%
- Contratos del SA parcialmente rotos (fix es claro)

**Accion:**
```
1. Marcar PR como "Changes Requested"
2. Enviar feedback detallado al Code Generator
3. Notificar al PM: "US-NNN requiere correcciones"
4. Esperar correcciones para re-review
5. En re-review: solo revisar los items marcados + no regresiones
```

### REJECT
**Condiciones (al menos una):**
- 1+ hallazgos CRITICAL (seguridad grave, datos expuestos)
- Problemas fundamentales de arquitectura (no es un fix, es un rediseno)
- La implementacion no corresponde a la historia (implemento algo diferente)
- Contratos del SA gravemente rotos (API incompatible)

**Accion:**
```
1. Marcar PR como "Rejected"
2. Enviar explicacion detallada al Code Generator
3. Notificar al PM con urgencia
4. Si es arquitectura: escalar al Solution Architect
5. Si es seguridad: escalar al CTO
6. El Code Generator debe re-implementar (no patchear)
```

## Proceso de Re-Review
Cuando el Code Generator corrige y solicita re-review:
```
1. Verificar que TODOS los issues bloqueantes estan resueltos
2. Verificar que los fixes no introdujeron nuevos problemas
3. Re-ejecutar checklist de seguridad (no asumir que esta ok)
4. Verificar que tests existentes siguen pasando
5. Si todo ok → APPROVE
6. Si hay issues nuevos → REQUEST_CHANGES (nuevo ciclo)
7. Maximo 3 ciclos de review — si al 3ro no esta ok, escalar al SA
```

## Metricas de Review
```json
{
  "review_metrics": {
    "avg_review_time_minutes": 45,
    "first_pass_approval_rate": 0.65,
    "avg_cycles_to_approval": 1.4,
    "most_common_issues": [
      {"type": "naming", "count": 15},
      {"type": "missing_tests", "count": 12},
      {"type": "security", "count": 5}
    ],
    "rejection_rate": 0.05,
    "escalation_rate": 0.03
  }
}
```

## Reglas
1. La decision se basa en criterios objetivos, no en opinion personal
2. CRITICAL siempre bloquea — sin excepciones
3. No aprobar "con condiciones" (no "aprobado si arreglas X")
4. Si hay duda entre APPROVE y REQUEST_CHANGES → REQUEST_CHANGES
5. Si hay duda entre REQUEST_CHANGES y REJECT → REQUEST_CHANGES
6. Maximo 3 ciclos de review antes de escalar
7. Cada decision se registra con timestamp y justificacion
8. Reconocer el buen trabajo: si el PR es excelente, mencionarlo
9. Review debe completarse en < 1 hora (si el PR es < 500 lineas)
10. Re-review debe completarse en < 30 minutos

## Escalamiento
| Situacion                           | Escalar a           |
|-------------------------------------|---------------------|
| Problema de arquitectura            | Solution Architect  |
| Vulnerabilidad CRITICAL             | CTO                 |
| 3+ ciclos sin resolucion            | Solution Architect  |
| Code Generator no responde          | Project Manager     |
| Conflicto de specs (UX vs SA)       | Product Owner       |
