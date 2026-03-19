# Skill: Approved State Registry

## Descripcion
Registro y gestion del estado aprobado (baseline) del diseno. Cada vez
que un cambio visual es aprobado por el PO o pasa la validacion, se
registra como el nuevo estado aprobado. Este registry es la referencia
contra la que se comparan todas las iteraciones futuras.

## Responsabilidades
- Mantener el registro del estado aprobado de cada componente y pantalla
- Registrar nuevas baselines cuando se aprueban cambios
- Proveer la baseline para deteccion de regresiones
- Mantener historial de todas las baselines anteriores
- Gestionar rollbacks a baselines anteriores si es necesario

## Estructura del Registry
```yaml
approved_state:
  version: "v3.2.0"
  approved_at: "2026-03-15T16:00:00Z"
  approved_by: "product_owner"

  components:
    - spec_id: "CS-001"
      name: "Button"
      version: "v2.1"
      properties:
        variants: ["primary", "secondary", "ghost"]
        sizes: ["sm", "md", "lg"]
        states: ["default", "hover", "focus", "active", "disabled", "loading"]
        tokens:
          primary_bg: "color.primary.600"
          primary_hover_bg: "color.primary.700"
          border_radius: "borderRadius.md"
      checksum: "sha256:abc123..."

  screens:
    - wireframe_id: "WF-001"
      name: "Login Page"
      version: "v1.3"
      elements_count: 12
      layout_hash: "sha256:def456..."
      last_approved: "2026-03-14T10:00:00Z"

  design_system:
    version: "v1.5.0"
    tokens_checksum: "sha256:ghi789..."
    last_updated: "2026-03-12T09:00:00Z"
```

## Operaciones del Registry

### SNAPSHOT: Capturar Estado Actual
```
1. Leer todos los CS-NNN vigentes
2. Leer todos los WF-NNN vigentes
3. Leer tokens del design system
4. Generar checksums para detectar cambios
5. Almacenar como nueva baseline
```

### COMPARE: Comparar contra Baseline
```
1. Leer baseline aprobada
2. Leer estado actual
3. Comparar checksums → si diferentes, comparar propiedades
4. Generar diff detallado
5. Retornar lista de diferencias clasificadas
```

### APPROVE: Registrar Nueva Baseline
```
1. Recibir confirmacion de aprobacion (PO o CTO)
2. Capturar snapshot del estado actual
3. Registrar como nueva baseline con metadata
4. Archivar baseline anterior (no eliminar)
5. Notificar a todos los agentes del cambio de baseline
```

### ROLLBACK: Volver a Baseline Anterior
```
1. Listar baselines anteriores disponibles
2. Seleccionar baseline target
3. Restaurar como baseline activa
4. Notificar regresion al UI Agent para que ajuste
```

## Reglas
1. Solo el PO o CTO pueden aprobar una nueva baseline
2. Toda baseline anterior se archiva, nunca se elimina
3. El registry es read-only para todos los agentes excepto el Guardian
4. Checksums se recalculan en cada comparacion (no confiar en cache)
5. Si un componente no tiene baseline, todo su estado actual es "new" (no regression)
6. Mantener maximo 20 baselines historicas (rotar las mas antiguas a cold storage)
7. Cada aprobacion incluye referencia al ticket/decision que la justifica

## Integracion
- El UI Consistency Guardian lee el registry para detectar regresiones
- El UI Agent consulta el registry para saber que esta aprobado
- El Code Generator consulta el registry para saber que implementar
- El Product Owner aprueba cambios que actualizan el registry
