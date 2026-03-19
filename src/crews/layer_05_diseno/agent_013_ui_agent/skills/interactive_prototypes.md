# Skill: Interactive Prototypes

## Descripcion
Creacion de prototipos interactivos en Figma que permiten navegar entre
pantallas simulando la experiencia real del usuario. Los prototipos sirven
para validacion con el cliente, testing de usabilidad, y como referencia
de comportamiento para el Code Generator.

## Responsabilidades
- Crear prototype connections entre pantallas hi-fi en Figma
- Definir transiciones y animaciones entre pantallas
- Configurar interacciones de componentes (hover, click, drag)
- Crear flujos de prototipo por Use Case
- Documentar interacciones para el Code Generator

## Tipos de Prototipo

### Prototipo de Flujo (Flow Prototype)
Conecta pantallas completas simulando un flujo de usuario.
- Basado en User Flow UF-NNN del UX Agent
- Cubre happy path completo
- Incluye al menos un camino de error
- Se usa para validacion con el cliente

### Prototipo de Componente (Component Prototype)
Muestra estados e interacciones de un componente individual.
- Basado en Component Spec CS-NNN
- Muestra todos los estados: default, hover, focus, active, disabled
- Se usa como referencia para el Code Generator

## Configuracion de Interacciones en Figma
```yaml
interactions:
  - trigger: "On Click"
    target: "Frame: WF-010 Dashboard"
    animation:
      type: "Smart Animate"
      duration: "300ms"
      easing: "ease-in-out"

  - trigger: "On Hover"
    target: "Component Variant: hover"
    animation:
      type: "Instant"

  - trigger: "After Delay"
    delay: "2000ms"
    target: "Frame: Toast dismissed"
    animation:
      type: "Dissolve"
      duration: "200ms"
```

## Transiciones Estandar
| Tipo de Navegacion     | Animacion        | Duracion | Easing       |
|------------------------|------------------|----------|--------------|
| Navegar a pagina       | Smart Animate    | 300ms    | ease-in-out  |
| Abrir modal            | Move In (bottom) | 250ms    | ease-out     |
| Cerrar modal           | Move Out (bottom)| 200ms    | ease-in      |
| Abrir dropdown         | Dissolve         | 150ms    | ease-out     |
| Toast notification     | Move In (top)    | 200ms    | ease-out     |
| Cambio de tab          | Instant          | 0ms      | —            |
| Loading → Content      | Dissolve         | 300ms    | ease-in-out  |

## Flujos de Prototipo Requeridos
Para cada sprint, crear prototipos de:
1. Happy path de cada historia nueva (minimo)
2. Flujo de error principal (si aplica)
3. Onboarding de nuevas features
4. Flujo completo de modulos criticos

## Reglas
1. Prototipos cubren happy path completo — no dejar pantallas sin conexion
2. Transiciones consistentes: misma accion → misma animacion en toda la app
3. No exagerar con animaciones — solo donde agrega valor
4. El prototipo NO es la spec — las specs son los archivos CS-NNN y WF-NNN
5. Actualizar prototipos cuando cambian las pantallas hi-fi
6. Incluir un frame "Start Here" al inicio de cada flujo prototipado
7. Nombrar flows en Figma con referencia al UF-NNN

## Documentacion para Code Generator
Exportar un resumen de interacciones para que el Code Generator implemente:
```yaml
interaction_map:
  screen: "WF-001"
  interactions:
    - element: "login_btn"
      event: "click"
      action: "navigate_to"
      target: "WF-010"
      animation: "page_transition_300ms"
    - element: "google_btn"
      event: "click"
      action: "open_popup"
      target: "OAuth Flow"
      animation: "popup_250ms"
```
