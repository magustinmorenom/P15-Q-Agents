# Skill: Code Smell Detection

## Descripcion
Deteccion sistematica de code smells en el codebase. Analiza estructura,
complejidad, duplicacion y patrones anti-pattern para identificar areas
del codigo que requieren refactoring.

## Responsabilidades
- Escanear modulos y archivos en busca de smells catalogados
- Clasificar smells por tipo, severidad e impacto
- Calcular metricas de complejidad ciclomatica
- Identificar hotspots (archivos con muchos smells + alta frecuencia de cambio)
- Generar reportes priorizados para el equipo

## Catalogo de Smells

### Nivel Metodo/Funcion
| Smell | Criterio | Severidad Base |
|-------|----------|---------------|
| Long Method | >30 lineas de logica | medium |
| Long Parameter List | >4 parametros | medium |
| Complex Conditional | >3 condiciones anidadas | high |
| Magic Numbers | literales sin nombre | low |
| Dead Code | codigo inalcanzable | medium |
| Nested Callbacks | >3 niveles de anidacion | high |

### Nivel Clase/Modulo
| Smell | Criterio | Severidad Base |
|-------|----------|---------------|
| Large Class | >300 LOC o >10 metodos publicos | high |
| God Object | >5 responsabilidades distintas | critical |
| Feature Envy | metodo usa >3 atributos de otra clase | medium |
| Data Class | clase con solo getters/setters | low |
| Refused Bequest | hereda pero no usa >50% de padre | medium |

### Nivel Codebase
| Smell | Criterio | Severidad Base |
|-------|----------|---------------|
| Duplicated Code | >5 lineas repetidas en >2 lugares | high |
| Shotgun Surgery | cambio toca >5 archivos | high |
| Circular Dependency | A depende de B depende de A | critical |
| Inconsistent Naming | >3 convenciones en mismo modulo | medium |

## Input
```yaml
scan_request:
  scope: "module" | "bounded_context" | "full_codebase"
  target: "src/crews/layer_07_ejecucion/"
  include_patterns: ["*.py", "*.ts"]
  exclude_patterns: ["*_test.py", "*.spec.ts", "__pycache__"]
  severity_threshold: "medium"  # ignorar smells de menor severidad
```

## Output
```json
{
  "scan_id": "SMELL-2026-0042",
  "timestamp": "2026-03-16T10:00:00Z",
  "scope": "module:layer_07",
  "total_smells": 15,
  "by_severity": { "critical": 1, "high": 4, "medium": 7, "low": 3 },
  "smells": [
    {
      "id": "S001",
      "file": "src/services/order_service.py",
      "line": 45,
      "type": "long_method",
      "severity": "high",
      "description": "process_order() tiene 67 lineas de logica",
      "suggested_refactoring": "Extract Method: separar validacion, calculo y persistencia",
      "effort": "M"
    }
  ],
  "hotspots": [
    { "file": "src/services/order_service.py", "smells": 5, "change_frequency": "high" }
  ]
}
```

## Reglas
1. No reportar smells en codigo de tests (pero si en codigo de produccion testeado)
2. Ajustar severidad segun frecuencia de cambio del archivo (hotspot analysis)
3. No reportar false positives: DTOs y models pueden ser "data classes" legitimamente
4. Priorizar smells en archivos con alta cobertura de tests (son seguros de refactorizar)
5. Respetar excepciones documentadas en .refactor-ignore
6. Cada smell debe incluir sugerencia de refactoring concreta

## Ejemplo de Uso
```
1. Recibir scope de escaneo
2. Listar archivos con directory_read
3. Leer cada archivo con file_read
4. Analizar con code_interpreter (AST, complejidad, duplicacion)
5. Consultar git_tool para frecuencia de cambio
6. Clasificar y priorizar smells
7. Generar reporte
8. Publicar via message_bus
```
