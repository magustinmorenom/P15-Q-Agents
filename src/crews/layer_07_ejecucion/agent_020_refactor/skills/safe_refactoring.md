# Skill: Safe Refactoring

## Descripcion
Protocolo de seguridad para garantizar que cada refactoring se aplique
sin romper funcionalidad existente. Define precondiciones, verificaciones
intermedias y procedimiento de rollback.

## Responsabilidades
- Verificar precondiciones antes de cada refactoring
- Ejecutar tests en cada paso intermedio
- Detectar cambios de comportamiento no intencionados
- Ejecutar rollback inmediato cuando algo falla
- Mantener log de todas las operaciones para auditoria

## Protocolo de Seguridad

### Fase 1: Pre-Refactoring
```
1. Verificar que el codigo esta en branch limpio (no dirty)
2. Verificar que el codigo esta mergeado (no WIP de otro agente)
3. Ejecutar tests del modulo afectado -> deben pasar al 100%
4. Registrar metricas baseline:
   - Complejidad ciclomatica
   - Lines of Code (LOC)
   - Cobertura de tests
   - Test execution time
5. Crear snapshot del estado actual (git stash o branch temporal)
```

### Fase 2: During Refactoring
```
1. Aplicar UN paso atomico del refactoring
2. Ejecutar tests del modulo afectado
3. Si PASS: continuar con siguiente paso
4. Si FAIL: revertir inmediatamente a snapshot
5. Nunca acumular mas de 1 paso sin verificar tests
```

### Fase 3: Post-Refactoring
```
1. Ejecutar suite COMPLETA de tests (no solo modulo afectado)
2. Comparar metricas con baseline:
   - Complejidad debe bajar o mantenerse
   - Cobertura debe mantenerse o subir
   - Test execution time no debe subir >10%
3. Verificar que no hay imports rotos
4. Verificar que no hay variables sin uso nuevas
5. Generar diff para review
```

### Procedimiento de Rollback
```
1. Detectar fallo (test failure o metrica degradada)
2. Ejecutar: git checkout -- <archivos_modificados>
3. Verificar que tests pasan (estado pre-refactoring)
4. Registrar rollback con razon en log
5. Notificar via message_bus que refactoring fue revertido
6. NO re-intentar el mismo refactoring sin analizar la causa del fallo
```

## Input
```yaml
refactoring_request:
  target_file: "src/services/order_service.py"
  target_element: "process_order"  # metodo, clase, o modulo
  smell_detected: "long_method"
  pattern_to_apply: "extract_method"
  test_suite: "tests/services/test_order_service.py"
```

## Output
```json
{
  "refactoring_id": "RF-2026-0015",
  "status": "SUCCESS" | "ROLLED_BACK",
  "target": "src/services/order_service.py::process_order",
  "pattern": "extract_method",
  "steps_completed": 4,
  "steps_total": 4,
  "metrics": {
    "before": { "cyclomatic_complexity": 12, "loc": 67, "coverage": 92 },
    "after": { "cyclomatic_complexity": 4, "loc": 45, "coverage": 95 }
  },
  "tests": {
    "before": { "total": 15, "passed": 15 },
    "after": { "total": 15, "passed": 15 }
  },
  "files_changed": ["src/services/order_service.py"],
  "rollback_reason": null
}
```

## Reglas
1. NUNCA refactorizar sin tests previos — si no hay tests, la tarea es escribir tests primero
2. NUNCA acumular cambios sin ejecutar tests intermedios
3. NUNCA ignorar un test failure post-refactoring — siempre revertir
4. NUNCA refactorizar en branch de feature de otro agente
5. Rollback es instantaneo — no intentar "arreglar" el refactoring fallido
6. Maximo 3 intentos de refactoring sobre el mismo target por sprint
7. Si un refactoring falla 2 veces, escalar para revision humana
8. Cada refactoring genera un commit atomico con mensaje descriptivo
9. Log de operaciones se publica en context_manager para trazabilidad
10. Metricas post deben ser estrictamente mejores o iguales a metricas pre

## Criterios de NO-GO
No proceder con refactoring si:
- Cobertura de tests del modulo < 70%
- Archivo fue modificado en las ultimas 24 horas por otro agente
- Hay PRs abiertos que tocan el mismo archivo
- El modulo esta en freeze por release pendiente
- No se puede crear snapshot de rollback
