# Skill: Dependency Graph Management

## Descripcion
Gestion del grafo dirigido aciclico (DAG) de dependencias entre tareas.
Distingue entre dependencias duras (bloqueantes) y blandas (ejecutables
con mocks). Detecta ciclos, calcula camino critico, y determina tareas
listas para ejecucion.

## Responsabilidades
- Mantener el DAG de dependencias actualizado
- Clasificar dependencias como hard (bloqueante) o soft (mock-first)
- Detectar y rechazar dependencias circulares
- Calcular el camino critico del pipeline
- Determinar tareas "ready" (sin hard deps pendientes)
- Notificar cuando una tarea completada desbloquea otras

## Tipos de Dependencia

### Hard Dependency (-->)
- La tarea NO puede comenzar hasta que la dependencia este completa
- Ejemplo: "Generar codigo" depende de "Aprobar diseno de API"
- Violacion: PROHIBIDA — el scheduling nunca la ignora

### Soft Dependency (-.->)
- La tarea PUEDE comenzar con mocks/stubs si la dependencia no esta lista
- Ejemplo: "Tests de integracion" soft-depende de "Deploy en staging"
- El output se marca como "provisional" hasta que la dep se resuelva

## Operaciones
```
add_dep(task_id, depends_on, type="hard")  -> Agregar dependencia
remove_dep(task_id, depends_on)            -> Eliminar dependencia
check(task_id)                              -> Verificar si tarea esta lista
get_ready()                                 -> Obtener todas las tareas listas
visualize()                                 -> Generar Mermaid del grafo
complete(task_id)                           -> Marcar tarea como completada
critical_path()                             -> Calcular camino critico
```

## Deteccion de Ciclos
Antes de agregar cualquier dependencia, verificar que no crea un ciclo:
```
SI has_path(depends_on, task_id) == true:
    RECHAZAR: "CIRCULAR DEPENDENCY DETECTED"
    NOTIFICAR: al agente que intento crear la dependencia
    REGISTRAR: como anomalia para analisis
```

## Camino Critico
El camino critico es la secuencia mas larga de hard dependencies.
Cualquier retraso en el camino critico retrasa todo el pipeline.
```
camino_critico = longest_path(DAG, source=tareas_sin_deps, sink=tareas_terminales)
```

## Output de Visualizacion
```mermaid
graph TD
    TSK001[US: Login] --> TSK005[API: Auth endpoint]
    TSK005 --> TSK010[Test: Auth integration]
    TSK002[US: Register] --> TSK006[API: Register endpoint]
    TSK006 -.->|soft| TSK010
    TSK005 --> TSK015[Deploy: Auth service]

    style TSK001 fill:#4CAF50
    style TSK005 fill:#FF9800
    style TSK010 fill:#9E9E9E
```

## Reglas
1. Toda tarea debe declarar sus dependencias ANTES de ser encolada
2. Dependencias circulares son SIEMPRE rechazadas — sin excepciones
3. El camino critico se recalcula cada vez que se completa una tarea
4. Cuando una tarea se completa, notificar INMEDIATAMENTE a las que dependen de ella
5. Mantener historial del grafo para analisis post-mortem

## Metricas de Exito
- 0 ciclos permitidos (100% deteccion)
- Camino critico recalculado en < 2 segundos
- Notificacion de desbloqueo en < 5 segundos desde completion
