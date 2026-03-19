# Skill: Component Spec

## Descripcion
Creacion de especificaciones detalladas de componentes de UI (CS-NNN).
Cada spec es un documento completo que le dice al Code Generator
exactamente como implementar un componente: variantes, estados,
tokens, slots, accesibilidad y comportamiento.

## Responsabilidades
- Identificar componentes desde wireframes del UX Agent
- Crear specs completas para cada componente
- Definir todas las variantes y estados
- Mapear tokens del design system a propiedades CSS
- Documentar requisitos de accesibilidad

## Nomenclatura
- Component Spec: CS-NNN (secuencial)
- Referencia: WF-NNN (wireframe de origen)
- Tokens: del design system vigente

## Formato de Component Spec
```yaml
spec:
  id: "CS-001"
  name: "Button"
  component_name: "Button"  # PascalCase para el codigo
  wireframe_source: "WF-001"
  description: "Boton de accion primario y secundario del sistema"

  variants:
    - name: "primary"
      tokens:
        background: "color.primary.600"
        color: "color.neutral.0"
        border: "none"
        borderRadius: "borderRadius.md"
        fontWeight: "typography.fontWeight.semibold"
    - name: "secondary"
      tokens:
        background: "color.neutral.0"
        color: "color.primary.600"
        border: "1px solid color.primary.600"
        borderRadius: "borderRadius.md"
    - name: "ghost"
      tokens:
        background: "transparent"
        color: "color.primary.600"
        border: "none"

  sizes:
    - name: "sm"
      tokens:
        padding: "spacing.1 spacing.3"
        fontSize: "typography.fontSize.sm"
        height: "32px"
    - name: "md"
      tokens:
        padding: "spacing.2 spacing.4"
        fontSize: "typography.fontSize.base"
        height: "40px"
    - name: "lg"
      tokens:
        padding: "spacing.3 spacing.6"
        fontSize: "typography.fontSize.lg"
        height: "48px"

  states:
    - name: "default"
      description: "Estado normal del boton"
    - name: "hover"
      token_overrides:
        background: "color.primary.700"
      transition: "background 150ms ease-in-out"
    - name: "focus"
      token_overrides:
        outline: "2px solid color.primary.400"
        outlineOffset: "2px"
    - name: "active"
      token_overrides:
        background: "color.primary.800"
    - name: "disabled"
      token_overrides:
        background: "color.neutral.200"
        color: "color.neutral.400"
        cursor: "not-allowed"
    - name: "loading"
      description: "Muestra spinner, deshabilita click"
      token_overrides:
        opacity: "0.7"
        cursor: "wait"

  slots:
    - name: "icon_left"
      type: "Icon"
      optional: true
    - name: "label"
      type: "string"
      required: true
    - name: "icon_right"
      type: "Icon"
      optional: true

  accessibility:
    role: "button"
    keyboard:
      - "Enter: activar boton"
      - "Space: activar boton"
      - "Tab: navegar al siguiente elemento"
    aria:
      - "aria-disabled cuando disabled"
      - "aria-busy cuando loading"
    contrast: "4.5:1 minimo para texto sobre fondo"
```

## Reglas
1. Cada propiedad visual DEBE referenciar un token del design system
2. No usar valores magicos (hardcoded colors, sizes)
3. Cada estado debe tener tokens definidos (no dejar al Code Generator adivinar)
4. Slots definen que contenido acepta el componente
5. Accesibilidad es obligatoria, no opcional
6. Si un componente tiene mas de 5 variantes, considerar dividirlo
7. Documentar edge cases: texto largo, contenido vacio, overflow

## Proceso de Creacion
```
1. Leer wireframe WF-NNN del UX Agent
2. Identificar componentes reutilizables
3. Verificar si ya existe un CS similar (evitar duplicados)
4. Definir variantes desde los usos en wireframes
5. Mapear tokens del design system
6. Definir estados interactivos
7. Documentar accesibilidad
8. Crear en Figma como componente reutilizable
9. Publicar spec en artifacts/ui/specs/CS-NNN.yaml
```
