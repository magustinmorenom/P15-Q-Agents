# Skill: Bounded Contexts (DDD)

## Descripcion
Identificacion y definicion de bounded contexts siguiendo Domain-Driven
Design. Cada bounded context encapsula un subdominio del negocio con su
propio modelo, lenguaje, y limites claros.

## Que es un Bounded Context
Un bounded context es un limite explicito dentro del cual un modelo de
dominio particular esta definido y es aplicable. Dentro del contexto,
los terminos tienen significado unico e inequivoco.

## Proceso de Identificacion
```
1. Leer historias de usuario y casos de uso del Functional Analyst
2. Identificar clusters de funcionalidad relacionada
3. Buscar terminos con significado diferente segun el contexto
   (ej: "usuario" en auth vs "usuario" en billing)
4. Definir limites donde el significado cambia
5. Nombrar cada bounded context con su Ubiquitous Language
6. Mapear relaciones entre contextos
```

## Componentes de un Bounded Context

### Entidades
- Objetos con identidad unica que persiste a traves del tiempo
- Ejemplo: User (id, email, name), Order (id, status, items)

### Value Objects
- Objetos sin identidad, definidos por sus atributos
- Inmutables: si cambia un atributo, se crea un nuevo VO
- Ejemplo: Email(value), Money(amount, currency), Address(street, city)

### Aggregates
- Cluster de entidades y VOs tratados como unidad para cambios de datos
- Tiene un Aggregate Root que es el unico punto de entrada
- Ejemplo: Order (root) -> OrderLine, ShippingAddress

### Domain Events
- Eventos que representan algo que paso en el dominio
- Formato: PastTense + Noun (ej: OrderPlaced, UserRegistered)
- Se publican via message bus para comunicacion entre contextos

## Tipos de Relaciones entre Contextos

### Shared Kernel
- Dos contextos comparten un subconjunto del modelo
- Cambios requieren acuerdo de ambos equipos
- Usar con precaucion — crea acoplamiento

### Customer-Supplier
- Un contexto (supplier) provee datos a otro (customer)
- El supplier define la API, el customer la consume
- Ejemplo: Auth (supplier) -> Billing (customer)

### Anti-Corruption Layer (ACL)
- Capa de traduccion entre contextos con modelos incompatibles
- Protege el modelo interno de cambios externos
- Ejemplo: ACL entre sistema legacy y sistema nuevo

### Published Language
- Contrato publico documentado (OpenAPI, AsyncAPI)
- Versionado independiente
- Cambios requieren backward compatibility

## Context Map (Mermaid)
```mermaid
graph TB
    AUTH[Auth Context] -->|Published Language| BILLING[Billing Context]
    AUTH -->|Shared Kernel| USER_MGMT[User Management]
    ORDERS[Orders Context] -->|Customer-Supplier| INVENTORY[Inventory Context]
    ORDERS -->|ACL| LEGACY[Legacy ERP]

    style AUTH fill:#4CAF50,color:white
    style BILLING fill:#2196F3,color:white
    style ORDERS fill:#FF9800,color:white
```

## Reglas
1. Un bounded context NO debe saber la implementacion interna de otro
2. Comunicacion entre contextos solo via contratos definidos o eventos
3. Cada contexto tiene su propio modelo de datos (puede duplicar datos)
4. Ubiquitous Language es obligatorio — mismo termino = mismo significado
5. Context Map se actualiza con cada nuevo bounded context

## Metricas de Exito
- 0 terminos ambiguos entre contextos
- 100% de relaciones documentadas con tipo
- Context Map actualizado y accesible para todos los agentes
