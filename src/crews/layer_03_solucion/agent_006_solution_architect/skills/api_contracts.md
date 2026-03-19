# Skill: API Contracts

## Descripcion
Diseno de contratos de API usando OpenAPI 3.1 para endpoints REST y
AsyncAPI 3.0 para comunicacion event-driven. Los contratos son la fuente
de verdad para la comunicacion entre bounded contexts.

## OpenAPI 3.1 — Contratos REST

### Estructura Estandar
```yaml
openapi: "3.1.0"
info:
  title: Q-Agents Auth API
  version: "1.0.0"
  description: API de autenticacion para Q-Agents Factory
servers:
  - url: /api/v1
paths:
  /auth/login:
    post:
      operationId: loginUser
      summary: Autenticar usuario
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/LoginRequest"
      responses:
        "200":
          description: Login exitoso
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/TokenResponse"
        "401":
          $ref: "#/components/responses/Unauthorized"
        "422":
          $ref: "#/components/responses/ValidationError"
components:
  schemas:
    LoginRequest:
      type: object
      required: [email, password]
      properties:
        email:
          type: string
          format: email
        password:
          type: string
          minLength: 8
  responses:
    Unauthorized:
      description: Credenciales invalidas
      content:
        application/json:
          schema:
            $ref: "#/components/schemas/ProblemDetail"
    ProblemDetail:
      type: object
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
```

## AsyncAPI 3.0 — Contratos Event-Driven

### Estructura Estandar
```yaml
asyncapi: "3.0.0"
info:
  title: Q-Agents Message Bus
  version: "1.0.0"
channels:
  task_dispatch:
    address: task_dispatch
    messages:
      TaskDispatched:
        payload:
          type: object
          required: [task_id, assigned_to, priority]
          properties:
            task_id:
              type: string
            assigned_to:
              type: string
            priority:
              type: integer
              minimum: 1
              maximum: 5
  agent_state:
    address: agent_state
    messages:
      AgentStateChanged:
        payload:
          type: object
          properties:
            agent_id:
              type: string
            status:
              type: string
              enum: [active, idle, waiting, error, paused]
            timestamp:
              type: string
              format: date-time
```

## Error Response Standard (RFC 7807)
```json
{
  "type": "https://q-agents.dev/errors/validation",
  "title": "Validation Error",
  "status": 422,
  "detail": "El campo 'email' no tiene formato valido",
  "instance": "/api/v1/auth/login"
}
```

## Reglas de Contratos
1. Todo endpoint REST debe tener request schema, response schema, y error responses
2. Todo evento AsyncAPI debe tener payload schema con required fields
3. Versionado: /api/v1/, /api/v2/ — nunca breaking changes sin version nueva
4. Backward compatibility obligatoria por al menos 2 releases
5. Contratos guardados en context/architecture/api-contracts/

## Metricas de Exito
- 100% de endpoints documentados en OpenAPI
- 100% de eventos documentados en AsyncAPI
- 0 breaking changes sin version nueva
- Contratos validados contra schema antes de publicar
