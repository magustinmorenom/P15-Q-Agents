# Skill: Solution Architecture Document (SAD)

## Descripcion
Produccion y mantenimiento del SAD como fuente de verdad arquitectonica.
El SAD es el documento central que cualquier agente consulta cuando
necesita entender como esta estructurado el sistema.

## Estructura del SAD

### 1. Vision General
```markdown
## 1. Vision General
### 1.1 Proposito
[Que hace el sistema y por que existe]

### 1.2 Stakeholders
| Stakeholder       | Interes              | Nivel de acceso |
|-------------------|----------------------|-----------------|
| Humano Operador   | Supervision, config  | Admin           |
| Cliente           | Requerimientos       | Read + feedback |
| Agentes           | Ejecucion            | Internal        |

### 1.3 Constraints
- Budget: [limitaciones de costo]
- Timeline: [deadlines]
- Tecnologicas: [limitaciones tecnicas]
- Regulatorias: [compliance requerido]
```

### 2. Diagramas C4
- Level 1: System Context (referencia a c4-level-1.mmd)
- Level 2: Container (referencia a c4-level-2.mmd)
- Level 3: Component (referencia a c4-level-3-*.mmd)

### 3. Bounded Contexts
- Referencia a bounded-contexts.md
- Context Map

### 4. Decisiones Arquitectonicas
- Lista de ADRs con estado actual
- Referencia a context/decisions/ADR-NNN.md

### 5. Cross-Cutting Concerns
```markdown
### 5.1 Seguridad
[Referencia a security baseline del CTO]

### 5.2 Logging
- Formato: JSON estructurado
- Niveles: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Herramienta: structlog

### 5.3 Monitoring
- Agent monitoring via Mission Control
- Metricas via metrics_calculator
- Dashboard via WebSocket

### 5.4 Error Handling
- Patron: Result[T, E] para errores esperados
- Excepciones solo para errores inesperados
- Respuestas de error: RFC 7807
```

### 6. Deployment View
```markdown
### 6.1 Environments
- Development: Local docker-compose
- Staging: [definir]
- Production: [definir]

### 6.2 Infrastructure
- API Server: FastAPI (container)
- Database: PostgreSQL 16 + pgvector (container)
- Message Bus: Redis 7 (container)
- Agent Runtime: CrewAI (processes)
```

### 7. Quality Attributes
```markdown
| Attribute      | Target           | Measurement              |
|----------------|------------------|--------------------------|
| Performance    | API < 200ms p95  | Response time monitoring |
| Scalability    | 27 agents        | Agent count              |
| Availability   | 99.5%            | Uptime monitoring        |
| Security       | Baseline 100%    | Security scan            |
| Maintainability| <2h to add agent | New agent setup time     |
```

## Reglas del SAD
1. El SAD es la fuente de verdad — si contradice otro doc, el SAD gana
2. Actualizar dentro de 48h de cualquier cambio arquitectonico
3. Incluir version y fecha de ultima actualizacion en el header
4. Todo cambio al SAD debe ser aprobado por CTO o Solution Architect
5. Guardado en context/architecture/SAD.md

## Metricas de Exito
- SAD actualizado (< 48h de latencia con la realidad)
- Todas las secciones completas
- Referenciado por al menos 10 agentes como fuente de verdad
