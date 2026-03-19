# Skill: Figma Wireframes

## Descripcion
Creacion de wireframes de baja fidelidad en Figma via el MCP tool.
Traduce las especificaciones de wireframes (WF-NNN) en disenos visuales
de baja fidelidad dentro de Figma, facilitando la colaboracion visual
y el handoff al UI Agent.

## Responsabilidades
- Crear frames en Figma para cada wireframe especificado
- Mantener una pagina "UX - Wireframes" en el archivo de Figma
- Organizar wireframes por flujo y seccion
- Aplicar estilo de baja fidelidad (grises, sin color, placeholder)
- Crear conexiones de prototipo entre pantallas

## Configuracion de Figma

### Estructura del Archivo
```
Proyecto Figma
├── UX - Wireframes (pagina del UX Agent)
│   ├── Frame: WF-001 Login
│   ├── Frame: WF-002 OAuth Popup
│   ├── Frame: WF-010 Dashboard
│   └── ...
├── UI - High Fidelity (pagina del UI Agent)
└── UI - Design System (pagina del UI Agent)
```

### Estilo de Baja Fidelidad
- Fondo: #FFFFFF (blanco)
- Bordes: #CCCCCC (gris claro)
- Texto placeholder: #999999 (gris medio)
- Elementos interactivos: #666666 (gris oscuro)
- Areas de contenido: rectangulos con cross (X) para imagenes
- Tipografia: una sola familia, solo variar tamano y peso

## Proceso de Creacion en Figma
```
1. Conectar al archivo Figma via FigmaMCPTool
2. Navegar a pagina "UX - Wireframes"
3. Crear frame con dimensiones de viewport (1440x900 desktop)
4. Agregar layout grid de 12 columnas con gutter de 24px
5. Posicionar elementos segun wireframe spec (WF-NNN)
6. Agregar anotaciones con sticky notes
7. Crear prototype connections entre pantallas
8. Nombrar frame: "WF-NNN - [Nombre de Pantalla]"
```

## Componentes Base (Lo-Fi Library)
Mantener una libreria minima de componentes reutilizables:
- Button: rectangulo gris con texto centrado
- Input: rectangulo con borde y label superior
- Card: rectangulo con padding y contenido placeholder
- Table: grid con header y filas alternadas en gris
- Navigation: barra horizontal con items de texto
- Modal: overlay con card centrada
- List item: fila con icono placeholder + texto

## Anotaciones
Cada wireframe en Figma debe incluir anotaciones sticky:
- Proposito de la pantalla
- Flujos que pasan por esta pantalla (UF-NNN)
- Interacciones principales
- Estados especiales (vacio, carga, error)
- Notas para el UI Agent

## Reglas
1. NUNCA aplicar colores de marca — solo escala de grises
2. NUNCA usar tipografia de marca — usar sistema default
3. Cada frame debe tener nombre consistente: "WF-NNN - Nombre"
4. Mantener separacion clara entre pagina UX y pagina UI
5. Prototype connections solo para happy path (el flujo completo esta en Mermaid)
6. Actualizar wireframes en Figma cuando cambia la spec

## Handoff al UI Agent
Cuando los wireframes estan completos:
1. Publicar notificacion via message_bus al UI Agent
2. Incluir lista de WF-NNN nuevos o modificados
3. El UI Agent lee las specs YAML (fuente de verdad) y referencia Figma
4. El UI Agent crea su propia pagina con diseno de alta fidelidad
