# Skill: Pipeline Visualization

## Descripcion
Generacion de visualizaciones en tiempo real del pipeline completo de la
fabrica de agentes. Muestra el flujo de trabajo desde el relevamiento hasta
la entrega, con estado de cada etapa y agente involucrado.

## Responsabilidades
- Generar diagrama del pipeline completo con estado de cada nodo
- Colorear nodos segun estado: verde=active, gris=idle, amarillo=waiting, rojo=error
- Mostrar flujo de datos entre capas y agentes
- Actualizar visualizacion en tiempo real via WebSocket
- Generar vistas por capa, por modulo, o vista global

## Input
- Snapshot de estados de agentes (de agent_monitoring)
- Grafo de dependencias de tareas activas
- Flujo de mensajes actual (de message_tracing)

## Output
Diagrama Mermaid actualizable:
```mermaid
graph TB
    subgraph L01[Layer 01 - Observabilidad]
        A001[Mission Control]:::active
    end
    subgraph L02[Layer 02 - Gobierno]
        A002[Orchestrator]:::active
        A003[Product Owner]:::idle
        A004[Project Manager]:::active
        A005[CTO Architect]:::idle
    end
    subgraph L03[Layer 03 - Solucion]
        A006[Solution Architect]:::waiting
        A007[Tech Evaluation]:::idle
    end

    A001 -.->|monitor| L02
    A002 -->|dispatch| A006

    classDef active fill:#4CAF50,color:white
    classDef idle fill:#9E9E9E,color:white
    classDef waiting fill:#FF9800,color:white
    classDef error fill:#F44336,color:white
```

## Vistas Disponibles
1. **Vista Global**: Todas las capas con agentes y flujo entre ellas
2. **Vista por Capa**: Detalle de una capa especifica con tareas en ejecucion
3. **Vista por Modulo**: Agentes asignados a un modulo de negocio especifico
4. **Vista de Flujo**: Solo el flujo de mensajes entre agentes activos
5. **Vista de Carga**: Heatmap de carga por agente (iteraciones usadas vs max)

## Reglas
1. Actualizar el diagrama cada 30 segundos (alineado con monitoring)
2. Mantener colores consistentes con la leyenda de estados
3. Mostrar solo agentes activos en vista de flujo (ocultar idle sin tareas)
4. En vista de carga, usar gradiente: verde < 50%, amarillo 50-80%, rojo > 80%
5. Incluir timestamp de ultima actualizacion en cada diagrama

## Publicacion
- WebSocket event_type: "pipeline_status"
- Formato: JSON con campo "mermaid" conteniendo el diagrama
- Dashboard renderiza el Mermaid en el cliente

## Metricas de Exito
- Diagrama actualizado en < 5 segundos despues del snapshot
- Todas las vistas disponibles sin error
- Latencia de renderizado < 2 segundos en el dashboard
