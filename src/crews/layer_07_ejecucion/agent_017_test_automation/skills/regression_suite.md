# Skill: Regression Suite

## Descripcion
Suite de tests de regresion que se ejecuta completa antes de cada deploy
para verificar que ningun cambio nuevo rompio funcionalidad existente.
La regression suite es sagrada: si falla, no se deployea.

## Responsabilidades
- Mantener la suite de regresion actualizada con cada historia
- Ejecutar la suite completa de forma eficiente
- Detectar tests que antes pasaban y ahora fallan (regresiones)
- Detectar tests flaky y gestionarlos
- Reportar resultados con detalle accionable

## Composicion de la Suite
```
Regression Suite
├── Smoke Tests (< 2 min)
│   └── Tests criticos minimos: app arranca, login funciona, API responde
├── Unit Tests (< 5 min)
│   └── Todos los unit tests del proyecto
├── Integration Tests (< 10 min)
│   └── Todos los integration tests
└── E2E Tests (< 15 min)
    └── Flujos criticos en Chromium
```

## Estrategia de Ejecucion

### Pre-merge (en cada PR)
```
1. Smoke tests → si falla, abortar inmediatamente
2. Unit tests → ejecutar completos
3. Integration tests → ejecutar solo modulos afectados por el PR
4. E2E tests → ejecutar solo flujos afectados
Timeout total: 15 minutos
```

### Pre-deploy (merge a main)
```
1. Smoke tests → si falla, abortar
2. Unit tests completos → paralelo
3. Integration tests completos → paralelo
4. E2E tests completos → secuencial (Chromium + Firefox)
Timeout total: 30 minutos
```

### Nightly (batch completo)
```
1. Todo lo anterior +
2. E2E en todos los browsers (Chromium, Firefox, WebKit)
3. E2E en dispositivos mobiles
4. Performance tests basicos
5. Accessibility scan automatizado
Timeout total: 60 minutos
```

## Deteccion de Regresiones
```
Para cada test ejecutado:
  IF resultado_actual == FAIL AND resultado_anterior == PASS:
    → REGRESSION DETECTED
    → Bloquear deploy
    → Notificar Code Generator con:
      - Nombre del test fallado
      - Error message
      - Stack trace
      - Ultimo commit que lo rompio (git bisect automatico si es posible)

  IF resultado_actual == PASS AND resultado_anterior == FAIL:
    → FIX DETECTED
    → Registrar como bug arreglado
```

## Manejo de Tests Flaky
Un test es "flaky" si falla intermitentemente:
```
Si un test falla en retry pero pasa en segundo intento:
  1. Marcarlo como "flaky" en el registro
  2. Si es flaky 3+ veces en 1 semana: requiere correccion
  3. Causas comunes:
     - Timing issues (agregar waitFor explicito)
     - Orden dependiente (hacer test independiente)
     - State leaking (limpiar state entre tests)
     - Race conditions (agregar sincronizacion)
  4. Si no se puede arreglar rapidamente: quarantine + ticket
```

## Reglas
1. La regression suite NUNCA se omite antes de deploy
2. Si un test falla, el deploy se bloquea hasta que se arregle
3. Agregar nuevos tests a la suite con cada historia completada
4. Nunca eliminar un test de regresion sin justificacion
5. Tests flaky se arreglan, no se ignoran
6. Quarantine es temporal (maximo 1 sprint)
7. Resultados se publican al dashboard automaticamente
8. Regression suite debe completar en < 30 minutos (pre-deploy)

## Formato de Resultado
```json
{
  "suite_run_id": "RS-2026-0316-001",
  "trigger": "pre-deploy",
  "started_at": "2026-03-16T14:00:00Z",
  "completed_at": "2026-03-16T14:25:00Z",
  "duration_minutes": 25,
  "verdict": "FAIL",
  "summary": {
    "total": 342, "passed": 340, "failed": 1, "skipped": 1
  },
  "regressions": [
    {
      "test": "PaymentService.processPayment should handle timeout",
      "file": "tests/unit/payments/payment.service.spec.ts:45",
      "error": "Expected timeout error, got success",
      "last_passed": "2026-03-15",
      "suspect_commit": "abc123"
    }
  ]
}
```
