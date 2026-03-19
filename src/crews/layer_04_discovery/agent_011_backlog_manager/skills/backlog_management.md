# Skill: Backlog Management

## Descripcion
Gestion integral del backlog de producto: creacion, organizacion, priorizacion
y mantenimiento del repositorio central de historias de usuario. El backlog es
la fuente de verdad que alimenta toda la ejecucion de la fabrica.

## Responsabilidades
- Mantener el backlog como fuente unica de verdad
- Asignar IDs secuenciales unicos (US-NNN)
- Organizar historias por modulo, sprint y prioridad
- Vincular historias bidireccionalmente con BR y UC
- Gestionar estados del ciclo de vida de cada historia
- Proveer vistas filtradas del backlog a otros agentes

## Estructura del Backlog
El backlog se almacena en formato YAML con la siguiente estructura:
```yaml
stories:
  - id: "US-042"
    title: "Login con Google OAuth"
    description: "Como usuario, quiero iniciar sesion con Google, para no crear una cuenta nueva"
    acceptance_criteria:
      - given: "El usuario esta en la pagina de login"
        when: "Hace click en 'Iniciar sesion con Google'"
        then: "Se redirige al flujo de OAuth de Google"
    linked_rules: ["BR-015", "BR-016"]
    linked_use_cases: ["UC-003"]
    module: "auth"
    type: "feature"
    priority: "high"
    complexity: "M"
    sprint: "sprint-03"
    status: "ready"
    created_at: "2026-03-15"
```

## Estados del Ciclo de Vida
```
draft → normalized → reviewed → ready → in_progress → done
                  ↘ needs_revision ↗
                  ↘ duplicate (terminal)
                  ↘ rejected (terminal)
```

## Reglas de Priorizacion
1. Historias con dependencias bloqueantes van primero
2. Historias vinculadas a BR criticas tienen prioridad alta
3. Tech-debt no puede superar el 20% del sprint
4. Historias sin ACs no pueden pasar a "ready"
5. Historias sin vinculacion a BR/UC se marcan como "needs_justification"

## Convenciones de ID
- User Stories: US-NNN (secuencial, nunca reutilizar)
- Business Rules: BR-NNN (referencia, no generado por este agente)
- Use Cases: UC-NNN (referencia, no generado por este agente)
- Design Specs: CS-NNN (referencia del UI Agent)

## Operaciones Soportadas
- CREATE: nueva historia desde el Functional Analyst o PO
- UPDATE: modificar campos de una historia existente
- LINK: vincular historia con BR, UC u otra historia
- PRIORITIZE: cambiar prioridad y posicion en backlog
- ARCHIVE: mover historias done/rejected a archivo
- QUERY: buscar historias por filtro (modulo, sprint, status, etc.)

## Integracion con Otros Agentes
- Functional Analyst (#008): provee historias en bruto
- Product Owner (#005): aprueba priorizacion y ACs
- Code Generator (#016): consume historias "ready"
- Test Automation (#017): consume ACs para generar tests
- Project Manager (#004): consume metricas del backlog
