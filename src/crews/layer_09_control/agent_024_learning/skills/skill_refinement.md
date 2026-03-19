# Skill: Skill Refinement

## Descripcion
Refinamiento continuo de los archivos de skill (.md) de los agentes.
Identifica skills que necesitan actualizacion basandose en errores de
ejecucion, feedback de agentes de control, y cambios en el proyecto.

## Responsabilidades
- Monitorear efectividad de skills actuales via metricas de agentes
- Detectar skills desactualizadas (no reflejan estado actual del proyecto)
- Proponer nuevas reglas basadas en errores observados
- Agregar ejemplos basados en casos reales exitosos y fallidos
- Remover instrucciones obsoletas o contradictorias

## Tipos de Refinamiento

### 1. Rule Addition
Agregar nueva regla cuando se detecta error recurrente no cubierto:
```markdown
## Reglas
...
11. Nunca generar migraciones que modifiquen mas de 3 tablas en un solo archivo
    (Agregada por Learning Agent: patron PAT-031, 5 ocurrencias en S04-S05)
```

### 2. Example Addition
Agregar ejemplo cuando se detecta ambiguedad en interpretacion:
```markdown
## Ejemplo de Uso
### Caso: tabla con >1M rows (agregado S05)
Cuando la tabla tiene mas de 1M rows, usar esta estrategia:
1. Crear columna nullable
2. Backfill en batches de 10,000
3. Agregar NOT NULL constraint
(Agregado por Learning Agent: agente fallaba al hacer ALTER directo)
```

### 3. Clarification
Clarificar instruccion ambigua que causa errores:
```markdown
Antes: "Optimizar queries lentas"
Despues: "Optimizar queries con EXPLAIN ANALYZE execution time > 100ms"
(Clarificado por Learning Agent: agente optimizaba queries de 5ms innecesariamente)
```

### 4. Removal
Remover instruccion obsoleta que causa confusion:
```markdown
Removido: "Usar Redis para caching de queries frecuentes"
Razon: ADR-012 revertido, ya no usamos Redis (causa error en agent_019)
```

## Input
```yaml
skill_refinement_request:
  agent_id: "agent_019_dba"
  skill_file: "skills/migration_management.md"
  trigger: "pattern" | "feedback" | "project_change"
  related_patterns: ["PAT-031"]
  related_errors: ["ERR-2026-0142", "ERR-2026-0158"]
```

## Output
```json
{
  "skill_refinements": [
    {
      "id": "SREF-042",
      "agent": "agent_019_dba",
      "skill": "migration_management.md",
      "type": "rule_addition",
      "section": "Reglas",
      "change": {
        "action": "add_after_rule_10",
        "content": "11. Tablas con >1M rows: siempre usar CREATE INDEX CONCURRENTLY\n    (nunca CREATE INDEX directo que lockea la tabla)\n    Evidencia: PAT-031, 5 incidentes de table lock en S04-S05"
      },
      "evidence": {
        "pattern": "PAT-031",
        "occurrences": 5,
        "sprints": ["S04", "S05"],
        "time_wasted_hours": 6
      },
      "expected_impact": "Eliminar table locks durante migraciones",
      "verification": "Zero table lock incidents in S06"
    }
  ]
}
```

## Reglas
1. Cada refinamiento debe estar respaldado por datos (patron o error concreto)
2. Agregar referencia al patron que motivo el cambio (trazabilidad)
3. No remover reglas sin verificar que ningun otro agente las necesita
4. Nuevas reglas se agregan al final de la lista (no reorganizar)
5. Ejemplos agregados deben ser de casos reales (exito o fallo)
6. Mantener skills en <100 lineas (si crece mucho, split en sub-skills)
7. Verificar que nuevo contenido no contradiga reglas existentes
8. Solo proponer — nunca modificar directamente archivos de skill
9. Refinamientos con expected_impact > 4 horas/sprint son priority high
10. Revisar efectividad de refinamientos implementados despues de 1 sprint

## Metricas de Efectividad
- **Before/After Error Rate**: tasa de error del agente antes y despues del refinamiento
- **Time to Effect**: sprints hasta que se observa mejora
- **False Positive Rate**: refinamientos que no tuvieron impacto
- **Revert Rate**: refinamientos que se tuvieron que revertir

## Ejemplo de Uso
```
1. Detectar patron de error via analyze_patterns
2. Identificar skill file relacionado via file_read
3. Analizar que instruccion falta o es ambigua
4. Proponer refinamiento especifico
5. Estimar impacto
6. Documentar propuesta con evidencia
7. Publicar via message_bus para review
8. Post-implementacion: verificar efectividad
```
