# Skill: Boundary Enforcement

## Descripcion
Control de fronteras entre bounded contexts y capas arquitectonicas.
Asegura que cada modulo solo acceda a otros modulos a traves de las
interfaces y caminos autorizados en el dependency map.

## Responsabilidades
- Mantener y verificar el dependency map del proyecto
- Detectar imports ilegales entre bounded contexts
- Verificar que la comunicacion cross-context use anti-corruption layers
- Detectar dependencias circulares
- Verificar respeto de layers (no saltar capas)

## Dependency Map
El dependency map define que modulo puede depender de que otro:
```yaml
dependency_map:
  allowed:
    - from: "layer_07_ejecucion/*"
      to: "layer_08_datos/*"
      via: "repository_interface"
    - from: "layer_06_diseno/*"
      to: "transversal_contexto/*"
      via: "context_manager_api"
  forbidden:
    - from: "layer_10_entrega/*"
      to: "layer_07_ejecucion/*"
      reason: "Entrega no debe depender de ejecucion directamente"
  shared_kernel:
    - "src/shared/types/"
    - "src/shared/events/"
    - "src/shared/errors/"
```

## Input
```yaml
boundary_check:
  scope: "full" | "module" | "pr"
  target: "src/crews/" | "PR-042"
  dependency_map_version: "1.3"
```

## Output
```json
{
  "boundary_report": {
    "timestamp": "2026-03-16T10:00:00Z",
    "total_modules": 27,
    "total_dependencies": 85,
    "authorized": 80,
    "violations": 5,
    "violations_detail": [
      {
        "type": "illegal_import",
        "from_module": "src/crews/layer_10_entrega/agent_025_cicd/",
        "to_module": "src/crews/layer_07_ejecucion/agent_006_backend/",
        "file": "src/crews/layer_10_entrega/agent_025_cicd/crew.py",
        "line": 12,
        "import_statement": "from src.crews.layer_07_ejecucion.agent_006_backend import utils",
        "severity": "high",
        "suggestion": "Usar message_bus para comunicacion cross-layer"
      }
    ],
    "dependency_graph_mermaid": "graph TD\n  A[layer_07] --> B[layer_08]\n  ..."
  }
}
```

## Tipos de Violacion
| Tipo | Severidad | Descripcion |
|------|-----------|-------------|
| illegal_import | HIGH | Import directo no autorizado en dependency map |
| circular_dependency | CRITICAL | A -> B -> C -> A |
| layer_skip | HIGH | Capa superior importa de capa no adyacente |
| acl_bypass | HIGH | Comunicacion cross-context sin anti-corruption layer |
| shared_kernel_abuse | MEDIUM | Uso de shared kernel para lo que deberia ser acl |
| transitive_dependency | LOW | Dependencia indirecta no declarada |

## Reglas
1. Circular dependencies son siempre CRITICAL y bloquean inmediatamente
2. Imports a shared kernel estan siempre permitidos
3. Imports a infrastructure tools estan siempre permitidos
4. Comunicacion cross-context DEBE usar message_bus o context_manager
5. No se permite import directo de un crew a otro crew
6. Layer violations se determinan por el numero de layer (ej: 10 no importa de 07)
7. El dependency map se versiona — usar la version vigente al momento del check
8. Nuevas dependencias requieren actualizacion del dependency map (via ADR)
9. Generar grafo Mermaid en cada reporte para visualizacion
10. Falsos positivos se registran en .boundary-exceptions

## Ejemplo de Uso
```
1. Obtener dependency map vigente via context_manager
2. Escanear todos los archivos Python/TypeScript en scope
3. Extraer imports de cada archivo
4. Verificar cada import contra dependency map
5. Detectar circulares con algoritmo de deteccion de ciclos
6. Generar grafo de dependencias
7. Compilar violaciones
8. Publicar reporte via message_bus
```
