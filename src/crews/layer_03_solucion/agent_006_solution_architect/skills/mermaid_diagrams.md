# Skill: Mermaid Diagrams

## Descripcion
Generacion de diagramas arquitectonicos en formato Mermaid para
documentacion, comunicacion, y visualizacion. Mermaid permite mantener
diagramas como codigo, facilitando versionado y actualizacion.

## Tipos de Diagramas Soportados

### 1. Flowchart (Flujo de Proceso)
```mermaid
graph TD
    A[Requerimiento] --> B{Priorizado?}
    B -->|Si| C[Asignar a Sprint]
    B -->|No| D[Backlog]
    C --> E[Ejecutar]
    E --> F{Tests pasan?}
    F -->|Si| G[Release]
    F -->|No| H[Fix]
    H --> E
```
Uso: Flujos de trabajo, decision trees, pipelines

### 2. Sequence (Secuencia)
```mermaid
sequenceDiagram
    participant PO as Product Owner
    participant ORC as Orchestrator
    participant CG as Code Generator
    participant TR as Test Runner

    PO->>ORC: Historia priorizada
    ORC->>CG: Asignar tarea
    CG->>CG: Generar codigo
    CG->>TR: Solicitar tests
    TR->>TR: Ejecutar tests
    TR-->>CG: Resultados
    CG-->>ORC: Tarea completada
```
Uso: Interacciones entre agentes, flujo de mensajes

### 3. Class (Clases/Entidades)
```mermaid
classDiagram
    class Agent {
        +String agent_id
        +String name
        +String layer
        +String status
        +execute_task(Task) TaskResult
    }
    class Task {
        +String task_id
        +String title
        +int priority
        +String status
    }
    Agent "1" --> "*" Task : executes
```
Uso: Modelos de dominio, relaciones entre entidades

### 4. Entity Relationship (ER)
```mermaid
erDiagram
    AGENT ||--o{ TASK : executes
    TASK }|--|| MODULE : belongs_to
    MODULE ||--|{ USER_STORY : contains
    USER_STORY ||--o{ ACCEPTANCE_CRITERIA : has
```
Uso: Modelos de datos, relaciones de base de datos

### 5. State (Estados)
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Active : task_assigned
    Active --> Waiting : dependency_blocked
    Waiting --> Active : dependency_resolved
    Active --> Error : execution_failed
    Error --> Idle : restarted
    Active --> Idle : task_completed
    Idle --> [*] : shutdown
```
Uso: Ciclo de vida de agentes, estados de tareas

### 6. C4 (Arquitectura)
Formato especial para diagramas C4 — ver skill c4_diagrams.md

## Reglas de Estilo
1. **Colores semanticos**:
   - Verde (#4CAF50): Activo, exitoso, aprobado
   - Azul (#2196F3): Informativo, neutral
   - Amarillo (#FF9800): Warning, en espera
   - Rojo (#F44336): Error, rechazado, critico
   - Gris (#9E9E9E): Inactivo, idle

2. **Labels**: Siempre incluir labels en las relaciones
3. **Tamano**: Maximo 15-20 nodos por diagrama (si hay mas, descomponer)
4. **Direccion**: TD (top-down) para jerarquias, LR (left-right) para flujos

## Generacion via Tool
```python
mermaid_generator(
    diagram_type="flowchart",
    content="graph TD\n    A --> B\n    B --> C",
    output_path="context/architecture/diagrams/my-diagram.mmd"
)
```

## Metricas de Exito
- Todo diagrama renderiza correctamente en Mermaid
- Maximo 20 nodos por diagrama
- Labels en todas las relaciones
- Diagramas guardados como .mmd para versionado
