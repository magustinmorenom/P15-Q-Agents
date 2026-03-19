# Skill: Build Diagnosis

## Descripcion
Diagnostico rapido y preciso de build failures en el pipeline CI/CD.
Clasifica el tipo de fallo, identifica la causa raiz, y propone un fix
concreto — todo en menos de 5 minutos.

## Responsabilidades
- Obtener y parsear logs de builds fallidos
- Clasificar el tipo de fallo (compilacion, tests, deps, docker, infra)
- Identificar root cause con precision (archivo, linea, comando)
- Determinar que commit introdujo el problema
- Proponer fix concreto y verificable
- Detectar y marcar flaky tests

## Taxonomia de Fallos

### Compilation / Syntax Errors
| Indicador en log | Causa probable | Fix |
|-----------------|----------------|-----|
| SyntaxError | Sintaxis invalida | Corregir sintaxis en archivo:linea |
| ImportError | Modulo no encontrado | Verificar path, agregar __init__.py |
| TypeError | Tipos incompatibles | Verificar type hints, castear |
| NameError | Variable no definida | Verificar scope, imports |

### Test Failures
| Indicador en log | Causa probable | Fix |
|-----------------|----------------|-----|
| AssertionError | Assertion fallo | Verificar expected vs actual |
| TimeoutError | Test tardo demasiado | Aumentar timeout o optimizar test |
| ConnectionError | Servicio externo no disponible | Mockear servicio |
| Flaky (pasa/falla random) | Race condition o timing | Agregar retry o fix race |

### Dependency Issues
| Indicador en log | Causa probable | Fix |
|-----------------|----------------|-----|
| ResolutionImpossible | Conflicto de versiones | Resolver conflict en lockfile |
| PackageNotFound | Package removido | Buscar alternativa o fix registry |
| HashMismatch | Lockfile desactualizado | Regenerar lockfile |

### Docker Build Failures
| Indicador en log | Causa probable | Fix |
|-----------------|----------------|-----|
| COPY failed | Archivo no existe en context | Verificar .dockerignore y paths |
| RUN failed | Comando fallo en build | Verificar script, deps de SO |
| No space left | Disco lleno | Limpiar layers/cache |

### Infrastructure
| Indicador en log | Causa probable | Fix |
|-----------------|----------------|-----|
| OOMKilled | Out of memory | Aumentar memory limit |
| Timeout | Job excedio tiempo limite | Optimizar o aumentar timeout |
| Disk full | Sin espacio en disco | Limpiar artifacts/cache |

## Input
```yaml
build_diagnosis_request:
  build_id: "BUILD-2026-0042"
  pipeline: "main-ci"
  log_path: "builds/BUILD-2026-0042/output.log"
  git_ref: "abc1234"
```

## Output
```json
{
  "diagnosis": {
    "build_id": "BUILD-2026-0042",
    "failure_type": "test_failure",
    "root_cause": {
      "test": "tests/services/test_order_service.py::test_create_order_async",
      "error": "AssertionError: expected status 201, got 500",
      "file": "src/services/order_service.py",
      "line": 45,
      "detail": "async handler missing await on db.commit()"
    },
    "culprit_commit": {
      "sha": "abc1234",
      "author": "agent_006_backend",
      "message": "Add async order creation endpoint",
      "date": "2026-03-16T09:30:00Z"
    },
    "proposed_fix": "Add 'await' before db.commit() on line 45 of order_service.py",
    "fix_effort": "S",
    "is_flaky": false,
    "time_to_diagnose_seconds": 45
  }
}
```

## Reglas
1. Diagnostico debe completarse en <5 minutos
2. Siempre buscar root cause — no conformarse con "test failed"
3. Si es flaky test: verificar con 3 ejecuciones previas antes de marcar
4. Proponer fix concreto con archivo y linea, no solo descripcion general
5. Si no se puede determinar root cause, escalar con toda la evidencia
6. Log parsing debe ser resistente a ruido (warnings, info logs)
7. Mantener base de conocimiento de errores frecuentes para diagnosis rapida
8. Si el fallo es infra (no codigo), no buscar culprit commit
9. Registrar tiempo de diagnostico para metricas de improvement
10. Publicar diagnostico via message_bus al agente responsable del fix

## Ejemplo de Uso
```
1. Obtener logs del build fallido con file_read
2. Parsear logs buscando patrones de error
3. Clasificar tipo de fallo
4. Si es test: leer test file y source file para entender assertion
5. Si es dep: leer lockfile y requirements
6. Identificar commit culprit con git_tool (diff del ultimo commit)
7. Formular fix
8. Publicar diagnostico
```
