# Skill: Contract Compliance

## Descripcion
Verificacion de cumplimiento de contratos entre modulos y servicios.
Valida que las interfaces expuestas (APIs, eventos, mensajes) cumplan
con las especificaciones contractuales definidas en la fase de diseno.

## Responsabilidades
- Verificar que APIs implementadas matcheen con specs OpenAPI/AsyncAPI
- Verificar que eventos emitidos cumplan con schemas definidos
- Verificar que mensajes entre agentes sigan el formato del protocolo
- Detectar breaking changes no autorizados
- Validar que contratos esten versionados correctamente

## Tipos de Contrato
1. **API Contracts**: OpenAPI specs para REST APIs
2. **Event Contracts**: AsyncAPI specs para eventos asincronos
3. **Message Contracts**: Schemas JSON para mensajes entre agentes
4. **Data Contracts**: Schemas de base de datos entre bounded contexts
5. **Interface Contracts**: Interfaces/protocols de Python entre modulos

## Input
```yaml
contract_check:
  scope: "api" | "events" | "messages" | "all"
  target: "src/crews/layer_07_ejecucion/"
  contract_source: "docs/contracts/"
```

## Output
```json
{
  "contract_report": {
    "timestamp": "2026-03-16T10:00:00Z",
    "total_contracts": 15,
    "compliant": 13,
    "violations": 2,
    "details": [
      {
        "contract": "orders-api-v2.yaml",
        "type": "api",
        "status": "VIOLATION",
        "issue": "POST /orders response schema missing 'shipping_method' field defined in contract",
        "file": "src/api/orders/routes.py",
        "line": 45,
        "breaking_change": true,
        "suggestion": "Add shipping_method to OrderResponse model"
      }
    ]
  }
}
```

## Reglas
1. Breaking changes en contratos de API son siempre CRITICAL
2. Campos adicionales no definidos en contrato son WARNING (no violation)
3. Campos faltantes definidos como required en contrato son VIOLATION
4. Tipos de datos deben matchear exactamente (string != int)
5. Enum values implementados deben ser subconjunto de los definidos en contrato
6. Contratos versionados: v2 puede extender v1 pero no contradecirlo
7. Contratos deprecados (>2 versiones atras) generan WARNING
8. Cada violacion de contrato debe incluir link al contrato fuente
9. Nuevos endpoints/eventos no definidos en contrato generan WARNING
10. El reporte incluye lista de contratos sin implementacion (dead contracts)

## Verificaciones por Tipo

### API Contracts (OpenAPI)
- Endpoints definidos estan implementados
- Request/Response schemas matchean
- Status codes documentados estan implementados
- Headers requeridos estan presentes
- Validacion de path parameters y query params

### Event Contracts (AsyncAPI)
- Eventos emitidos tienen schema definido
- Payload matchea con schema
- Nombre de evento sigue convencion
- Metadata requerida esta presente (timestamp, source, correlation_id)

### Message Contracts (Agent Protocol)
- Mensajes entre agentes siguen formato del bus
- Campos requeridos presentes (from, to, type, payload, timestamp)
- Payload schema matchea con contrato del tipo de mensaje

## Ejemplo de Uso
```
1. Obtener contratos vigentes via context_manager
2. Listar implementaciones en scope con directory_read
3. Para cada contrato, encontrar su implementacion
4. Comparar spec vs implementacion campo por campo
5. Detectar breaking changes comparando con version anterior
6. Compilar violaciones
7. Publicar reporte via message_bus
8. Si hay breaking changes: bloquear y escalar
```
