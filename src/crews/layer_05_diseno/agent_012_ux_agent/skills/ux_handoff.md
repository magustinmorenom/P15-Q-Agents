# Skill: UX Handoff

## Descripcion
Proceso formal de entrega del output de UX al UI Agent (#013).
Define que se entrega, en que formato, que debe validarse, y como
se comunica el handoff para asegurar una transicion sin fricciones
entre UX y UI.

## Responsabilidades
- Compilar paquete de entrega completo para el UI Agent
- Validar completitud del paquete antes de entregar
- Comunicar el handoff via message bus
- Responder consultas del UI Agent sobre decisiones de UX
- Mantener trazabilidad del estado de cada entrega

## Contenido del Paquete de Handoff
```yaml
handoff:
  id: "HO-NNN"
  timestamp: "2026-03-16T10:00:00Z"
  scope: "Sprint 03 - Modulo Auth"
  deliverables:
    user_flows:
      - "UF-001: Login basico"
      - "UF-003: Login con Google OAuth"
      - "UF-004: Recuperar contrasena"
    wireframes:
      - "WF-001: Login Page"
      - "WF-002: OAuth Popup"
      - "WF-003: Registro Post-OAuth"
      - "WF-004: Recuperar Contrasena"
    navigation_map: "NAV-001: Sitemap v2"
    figma_page: "UX - Wireframes"
  dependencies:
    use_cases: ["UC-001", "UC-003", "UC-004"]
    stories: ["US-001", "US-042", "US-043"]
```

## Checklist de Validacion Pre-Handoff
Antes de entregar al UI Agent, verificar:

### User Flows
- [ ] Cada UC tiene al menos un UF asociado
- [ ] Happy path claramente marcado
- [ ] Caminos de error con resolucion
- [ ] Sin nodos huerfanos ni loops infinitos
- [ ] Pantallas WF-NNN referenciadas existen

### Wireframes
- [ ] Cada pantalla referenciada en UF tiene spec WF-NNN
- [ ] Proposito definido para cada pantalla
- [ ] Layout completo con todos los elementos
- [ ] Interacciones documentadas
- [ ] Estados especiales: vacio, carga, error
- [ ] Responsive definido: desktop, tablet, mobile

### Navigation Map
- [ ] Todas las pantallas WF-NNN estan en el sitemap
- [ ] Profundidad maxima 3 niveles
- [ ] Menu principal entre 5-9 items
- [ ] Breadcrumbs definidos

## Proceso de Handoff
```
1. Compilar paquete: flows + wireframes + navigation
2. Ejecutar checklist de validacion
3. Si hay items faltantes, completar antes de entregar
4. Escribir paquete en artifacts/ux/handoffs/HO-NNN.yaml
5. Publicar en message_bus:
   {to: "ui_agent", type: "ux_handoff", handoff_id: "HO-NNN"}
6. Registrar en context manager para trazabilidad
7. Estado: "delivered" → esperar ACK del UI Agent
```

## Comunicacion Post-Handoff
- El UI Agent puede consultar decisiones de UX via message bus
- Responder con referencia al artefacto (UF-NNN, WF-NNN) y justificacion
- Si el UI Agent propone cambios estructurales, evaluar impacto en UX
- Cambios aprobados se reflejan en los artefactos UX (nueva version)

## Reglas
1. Nunca entregar un paquete incompleto (mejor retrasar que entregar parcial)
2. El UI Agent NO debe modificar estructura — solo agregar diseno visual
3. Si hay conflicto entre UX y UI, escalar al Product Owner
4. Cada handoff tiene version: si cambia algo post-handoff, crear nueva version
5. Mantener changelog de cambios entre versiones del handoff
6. El handoff es el contrato: el UI Agent respeta la estructura de UX
