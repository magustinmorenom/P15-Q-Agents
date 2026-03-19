# Skill: Coverage Reporting

## Descripcion
Generacion de reportes de cobertura de tests que miden tanto la cobertura
de codigo (lineas, branches, funciones) como la cobertura funcional
(ACs, contratos, flujos). El reporte informa decisiones sobre calidad
y areas que necesitan mas tests.

## Responsabilidades
- Medir cobertura de codigo con herramientas estandar
- Medir cobertura funcional (ACs cubiertos por tests)
- Identificar gaps de cobertura
- Generar tendencias entre sprints
- Publicar metricas al dashboard

## Tipos de Cobertura

### 1. Cobertura de Codigo
Medida con herramientas estandar (Istanbul/nyc, pytest-cov):

```json
{
  "line_coverage": {
    "global": 84.2,
    "by_module": {
      "auth": 92.1,
      "payments": 78.3,
      "dashboard": 81.5,
      "shared": 95.0
    }
  },
  "branch_coverage": {
    "global": 76.8,
    "by_module": { }
  },
  "function_coverage": {
    "global": 88.4,
    "by_module": { }
  }
}
```

### 2. Cobertura de ACs (Funcional)
Cada AC tiene al menos un test que lo verifica:
```json
{
  "ac_coverage": {
    "total_acs": 85,
    "covered_acs": 79,
    "uncovered_acs": 6,
    "coverage_percentage": 92.9,
    "uncovered_list": [
      {"story": "US-067", "ac": "AC-3", "description": "Error de timeout en pago"},
      {"story": "US-071", "ac": "AC-2", "description": "Exportar PDF con graficos"}
    ]
  }
}
```

### 3. Cobertura de Contratos (API)
Endpoints documentados vs testeados:
```json
{
  "contract_coverage": {
    "total_endpoints": 24,
    "tested_endpoints": 22,
    "untested_endpoints": 2,
    "coverage_percentage": 91.7,
    "untested_list": [
      "DELETE /api/users/:id",
      "PATCH /api/settings/notifications"
    ]
  }
}
```

## Umbrales y Quality Gates
| Metrica              | Minimo | Objetivo | Excelente |
|----------------------|--------|----------|-----------|
| Line coverage        | 80%    | 85%      | 90%+      |
| Branch coverage      | 70%    | 80%      | 85%+      |
| Function coverage    | 85%    | 90%      | 95%+      |
| AC coverage          | 100%   | 100%     | 100%      |
| Contract coverage    | 90%    | 95%      | 100%      |

## Reporte Consolidado
```json
{
  "report_id": "COV-2026-S05-001",
  "sprint": "sprint-05",
  "date": "2026-03-16",
  "code_coverage": {
    "lines": 84.2,
    "branches": 76.8,
    "functions": 88.4
  },
  "functional_coverage": {
    "ac_coverage": 92.9,
    "contract_coverage": 91.7
  },
  "quality_gates": {
    "line_coverage_pass": true,
    "branch_coverage_pass": true,
    "ac_coverage_pass": false,
    "overall": "WARNING"
  },
  "trend": {
    "vs_previous_sprint": "+2.3% lines, +1.1% ACs",
    "direction": "improving"
  },
  "gaps": [
    {"type": "uncovered_ac", "detail": "US-067 AC-3: timeout en pago"},
    {"type": "low_module", "detail": "payments module: 78.3% (below 80%)"}
  ],
  "recommendations": [
    "Agregar test para US-067 AC-3 (timeout en pago)",
    "Mejorar coverage del modulo payments (78.3% → 80%+)",
    "Agregar integration test para DELETE /api/users/:id"
  ]
}
```

## Reglas
1. Coverage de ACs debe ser 100% — no es negociable
2. Line coverage nunca debe bajar entre sprints
3. Modulos nuevos deben nacer con >= 80% coverage
4. Reportes se generan automaticamente post-regression suite
5. Gaps de cobertura se priorizan: ACs > contratos > lineas
6. Coverage alto no implica calidad (tests pueden ser triviales)
7. Revisar que tests tengan assertions significativas, no solo coverage
