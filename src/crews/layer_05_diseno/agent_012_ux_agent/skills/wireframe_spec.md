# Skill: Wireframe Specification

## Descripcion
Creacion de especificaciones detalladas de wireframes de baja fidelidad.
Cada wireframe describe estructura, layout, elementos de UI, interacciones
y comportamiento responsive de una pantalla. Es el blueprint que el UI Agent
usara para crear el diseno de alta fidelidad.

## Responsabilidades
- Definir estructura y layout de cada pantalla
- Especificar cada elemento de UI con sus propiedades
- Documentar interacciones y transiciones
- Definir variaciones responsive
- Vincular con user flows y use cases

## Nomenclatura
- Wireframe: WF-NNN (secuencial)
- Vinculado a: UF-NNN (User Flows), UC-NNN (Use Cases)

## Formato de Especificacion
```yaml
wireframe:
  id: "WF-001"
  name: "Login Page"
  purpose: "Permitir al usuario autenticarse en el sistema"
  linked_flows: ["UF-001", "UF-003"]
  linked_stories: ["US-001", "US-042"]

  layout:
    type: "centered-card"
    max_width: "480px"
    areas:
      - name: "header"
        content: "Logo + nombre de la app"
      - name: "form"
        content: "Formulario de login"
      - name: "alternatives"
        content: "Opciones alternativas de login"
      - name: "footer"
        content: "Links secundarios"

  elements:
    - id: "logo"
      type: "image"
      area: "header"
      description: "Logo de la aplicacion, centrado"

    - id: "email_input"
      type: "text_input"
      area: "form"
      label: "Email"
      placeholder: "tu@email.com"
      validation: "email format required"
      required: true

    - id: "submit_btn"
      type: "button"
      area: "form"
      label: "Iniciar sesion"
      variant: "primary"
      action: "submit_login_form"
      states: ["default", "loading", "disabled"]

  interactions:
    - trigger: "click submit_btn"
      action: "validate form → POST /auth/login"
      success: "navigate to WF-010 (Dashboard)"
      error: "show inline error message"

  responsive:
    desktop:
      layout: "centered-card, max-width 480px"
    tablet:
      layout: "centered-card, max-width 420px"
    mobile:
      layout: "full-width, padding 16px"
```

## Reglas de Wireframe
1. Cada pantalla tiene UN proposito principal claramente definido
2. Jerarquia visual: H1 para titulo principal, H2 para secciones, H3 para sub-secciones
3. Formularios: maximo 7 campos visibles sin scroll
4. Botones de accion primaria: maximo 1 por pantalla visible
5. Mensajes de feedback: especificar para exito, error, warning e info
6. Elementos interactivos deben tener estados: default, hover, focus, active, disabled
7. No incluir colores ni tipografia especifica (eso es del UI Agent)
8. Siempre incluir estado vacio (que se muestra sin datos)
9. Siempre incluir estado de carga (loading/skeleton)
10. Maximo 3 niveles de profundidad en la jerarquia de layout

## Proceso de Creacion
```
1. Identificar pantalla desde el user flow (UF-NNN)
2. Definir proposito principal de la pantalla
3. Disenar layout en grid de 12 columnas
4. Listar elementos de UI en orden de jerarquia
5. Definir interacciones para cada elemento interactivo
6. Especificar estados especiales: vacio, carga, error
7. Definir variaciones responsive (desktop, tablet, mobile)
8. Vincular con flows y stories
9. Opcionalmente: crear en Figma como wireframe lo-fi
```

## Entrega al UI Agent
El wireframe spec es el input principal del UI Agent (#013). Debe incluir
toda la informacion estructural para que el UI Agent solo necesite agregar:
- Colores y tokens de diseno
- Tipografia exacta
- Iconografia
- Espaciado preciso (basado en el grid)
- Animaciones y microinteracciones
