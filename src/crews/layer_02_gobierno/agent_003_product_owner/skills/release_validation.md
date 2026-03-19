# Skill: Release Validation

## Descripcion
Validacion de releases contra criterios de aceptacion definidos. El Product
Owner verifica que cada modulo de la release cumple con los criterios
establecidos antes de aprobar su pase a produccion.

## Proceso de Validacion
```
1. Recibir notificacion de release candidata del equipo de entrega
2. Obtener lista de modulos incluidos en la release
3. Para cada modulo:
   a. Leer criterios de aceptacion del contexto
   b. Verificar evidencia de cumplimiento por criterio
   c. Clasificar: PASS, FAIL, NOT_TESTED
4. Calcular porcentaje de cumplimiento
5. Emitir decision: APPROVED, APPROVED_WITH_NOTES, REJECTED
6. Publicar resultado al Orchestrator y equipo de entrega
```

## Clasificacion de Criterios
- **PASS**: Criterio cumplido con evidencia verificable (test verde, screenshot, log)
- **FAIL**: Criterio no cumplido o con defecto verificado
- **NOT_TESTED**: Criterio sin evidencia (no se probo o evidencia perdida)

## Reglas de Decision
```
SI 100% PASS:
    -> APPROVED (release procede sin restricciones)

SI >= 90% PASS AND 0 FAIL en criterios criticos:
    -> APPROVED_WITH_NOTES (release procede con observaciones documentadas)

SI < 90% PASS:
    -> REJECTED (release vuelve a desarrollo)

SI algun criterio critico es FAIL:
    -> REJECTED (independiente del porcentaje)

SI > 10% NOT_TESTED:
    -> REJECTED (falta cobertura de testing)
```

## Criterios Criticos (nunca pueden ser FAIL)
- Criterios de seguridad (autenticacion, autorizacion, sanitizacion)
- Criterios de integridad de datos (no perder datos, no corromper)
- Criterios de disponibilidad (sistema operativo despues del deploy)
- Criterios regulatorios (compliance, GDPR, etc.)

## Formato del Reporte
```json
{
  "release_id": "REL-2026-03-16-v1.2.0",
  "validated_at": "2026-03-16T16:00:00Z",
  "modules": [
    {
      "module": "autenticacion",
      "criteria_total": 12,
      "pass": 11,
      "fail": 0,
      "not_tested": 1,
      "compliance": 91.7,
      "details": [
        {"ac_id": "US-042/AC-001", "result": "PASS", "evidence": "test_auth_2fa.py::test_login_success"},
        {"ac_id": "US-042/AC-005", "result": "NOT_TESTED", "note": "Performance test pending"}
      ]
    }
  ],
  "decision": "APPROVED_WITH_NOTES",
  "notes": "Performance testing pendiente para modulo auth. Aprobado con nota.",
  "validated_by": "agent_003"
}
```

## Metricas de Exito
- 100% de releases validadas antes de pase a produccion
- 0 releases aprobadas con criterios criticos en FAIL
- Tiempo de validacion < 30 minutos por release
- Tasa de releases APPROVED en primer intento > 70%
