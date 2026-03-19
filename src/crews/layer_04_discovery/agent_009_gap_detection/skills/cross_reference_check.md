# Skill: Cross-Reference Check

## Descripcion
Verificacion de trazabilidad entre artefactos de requerimientos. Asegura
que cada artefacto esta correctamente vinculado a sus fuentes y
dependientes, detectando huerfanos y enlaces faltantes.

## Modelo de Trazabilidad
```
Sesion (SES) --> Historia de Usuario (US) --> Criterio de Aceptacion (AC)
Sesion (SES) --> Regla de Negocio (BR)
Historia (US) --> Caso de Uso (UC)
Historia (US) --> Regla de Negocio (BR) [aplicabilidad]
Historia (US) --> Bounded Context (BC)
Criterio (AC) --> Test Case (TC) [futuro, en Layer 07]
```

## Verificaciones de Trazabilidad

### 1. Hacia Atras (Origen)
Cada artefacto tiene una fuente documentada:
```
US-042 -> SES-2026-03-10-001  (OK: trazable a sesion)
US-043 -> ???                  (GAP: historia sin sesion de origen)
BR-012 -> SES-2026-03-10-001  (OK)
BR-015 -> ???                  (GAP: regla sin sesion de origen)
```

### 2. Hacia Adelante (Dependientes)
Cada artefacto tiene sus dependientes necesarios:
```
US-042 -> AC-001, AC-002, AC-003  (OK: tiene criterios)
US-043 -> ???                      (GAP: historia sin criterios de aceptacion)
US-042 -> UC-005                   (OK: tiene caso de uso)
US-044 -> ???                      (GAP: historia sin caso de uso)
```

### 3. Lateral (Relaciones)
Reglas de negocio vinculadas a historias donde se aplican:
```
BR-012 -> US-042, US-043  (OK: regla vinculada a historias)
BR-015 -> ???              (GAP: regla sin historias donde aplicar)
```

## Matriz de Trazabilidad
```markdown
| Artifact  | Fuente     | Dependientes      | Estado    |
|-----------|------------|-------------------|-----------|
| US-042    | SES-001    | AC-001..003, UC-5 | Completo  |
| US-043    | SES-001    | -                 | GAPS: AC  |
| US-044    | -          | AC-010            | GAPS: SES |
| BR-012    | SES-001    | US-042, US-043    | Completo  |
| BR-015    | -          | -                 | GAPS: ALL |
```

## Deteccion por Busqueda Semantica
Usar vector_search para encontrar artefactos que:
- Mencionan los mismos conceptos pero no estan vinculados
- Podrian estar duplicados (contenido similar, IDs diferentes)
- Pertenecen al mismo dominio pero estan en modulos diferentes

```
Busqueda: "autenticacion dos factores login"
Resultados:
  - US-042 (vinculado a UC-005) OK
  - BR-019 (no vinculado a US-042) POSIBLE ENLACE FALTANTE
```

## Tipos de Problemas Detectados
1. **Huerfano**: Artefacto sin ningun enlace (ni fuente ni dependiente)
2. **Sin origen**: Artefacto sin sesion de relevamiento (de donde salio?)
3. **Sin dependientes**: Historia sin criterios o sin caso de uso
4. **Enlace roto**: Referencia a un artefacto que no existe
5. **Posible duplicado**: Dos artefactos con contenido muy similar

## Output
```json
{
  "module": "autenticacion",
  "total_artifacts": 25,
  "fully_traced": 20,
  "coverage_pct": 80,
  "orphans": ["BR-015"],
  "missing_forward_links": [
    {"artifact": "US-043", "missing": "acceptance_criteria"}
  ],
  "missing_backward_links": [
    {"artifact": "US-044", "missing": "session_reference"}
  ],
  "broken_links": [],
  "semantic_suggestions": [
    {"artifact": "BR-019", "possibly_related_to": "US-042", "confidence": 0.85}
  ]
}
```

## Reglas
1. Toda historia DEBE tener sesion de origen
2. Toda historia DEBE tener al menos 1 criterio de aceptacion
3. Toda regla DEBE estar vinculada a al menos 1 historia
4. Links rotos (referencia a ID inexistente) son siempre CRITICAL
5. Ejecutar cross-reference cada vez que se agrega un artefacto nuevo

## Metricas de Exito
- Trazabilidad > 95% (artefactos completamente trazados)
- 0 enlaces rotos
- 0 huerfanos en backlog activo
