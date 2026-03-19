# Skill: C4 Diagrams

## Descripcion
Generacion de diagramas C4 (Context, Containers, Components) para
documentar la arquitectura del sistema a diferentes niveles de abstraccion.
Se genera en formato Mermaid para facil mantenimiento y versionado.

## Niveles C4

### Level 1: System Context
Muestra el sistema como una caja negra y sus interacciones con usuarios
y sistemas externos. Es el diagrama mas alto nivel — para stakeholders
no tecnicos.

```mermaid
C4Context
    title System Context — Q-Agents Factory

    Person(human, "Humano Operador", "Supervisa y configura la fabrica")
    Person(client, "Cliente", "Provee requerimientos y feedback")

    System(factory, "Q-Agents Factory", "Fabrica de software multi-agente")

    System_Ext(github, "GitHub", "Repositorio de codigo")
    System_Ext(anthropic, "Anthropic API", "LLM provider")
    System_Ext(telegram, "Telegram", "Canal de comunicacion")

    Rel(human, factory, "Supervisa, configura")
    Rel(client, factory, "Provee requerimientos")
    Rel(factory, github, "Push code, PRs")
    Rel(factory, anthropic, "LLM requests")
    Rel(factory, telegram, "Notificaciones")
```

### Level 2: Container
Muestra los containers (servicios, bases de datos, colas) dentro del
sistema. Para equipos tecnicos.

```mermaid
C4Container
    title Container Diagram — Q-Agents Factory

    Container(api, "API Server", "FastAPI", "REST API + WebSocket")
    Container(agents, "Agent Crews", "CrewAI", "27 agentes en 10 layers")
    ContainerDb(postgres, "PostgreSQL", "Datos + pgvector")
    ContainerDb(redis, "Redis", "Message Bus + Cache")
    Container(dashboard, "Dashboard", "React", "Mission Control UI")

    Rel(api, agents, "Triggers, queries")
    Rel(agents, redis, "Pub/Sub events")
    Rel(agents, postgres, "Read/Write context")
    Rel(dashboard, api, "WebSocket, REST")
```

### Level 3: Component
Muestra los componentes dentro de un container. Para desarrolladores.

```mermaid
C4Component
    title Component Diagram — Agent Crews Container

    Component(l01, "Layer 01: Observabilidad", "Mission Control")
    Component(l02, "Layer 02: Gobierno", "Orchestrator, PO, PM, CTO")
    Component(l03, "Layer 03: Solucion", "Solution Architect, Tech Eval")
    Component(l04, "Layer 04: Discovery", "Analyst, Gap, Client, Backlog")
    Component(l07, "Layer 07: Ejecucion", "CodeGen, Test, Review, Refactor")

    Rel(l02, l01, "Status updates")
    Rel(l02, l04, "Task dispatch")
    Rel(l04, l03, "Architecture input")
    Rel(l03, l07, "Build specs")
```

## Reglas de los Diagramas C4
1. **Level 1**: Maximo 10 elementos. Audiencia: stakeholders no tecnicos
2. **Level 2**: Maximo 15 containers. Audiencia: equipo tecnico
3. **Level 3**: Un diagrama por container. Audiencia: desarrolladores
4. Cada elemento tiene: nombre, tecnologia, descripcion breve
5. Cada relacion tiene: label describiendo que fluye

## Generacion
- Usar mermaid_generator tool para producir los diagramas
- Guardar en context/architecture/diagrams/c4-level-N.mmd
- Incluir en el SAD con referencia al archivo

## Actualizacion
- Level 1: Solo cambia cuando se agrega/quita un sistema externo
- Level 2: Cambia cuando se agrega/quita un container/servicio
- Level 3: Cambia cuando se agrega/quita un componente significativo

## Metricas de Exito
- 3 niveles de C4 disponibles y actualizados
- Diagramas comprensibles sin explicacion adicional
- Actualizados dentro de 48h de un cambio arquitectonico
