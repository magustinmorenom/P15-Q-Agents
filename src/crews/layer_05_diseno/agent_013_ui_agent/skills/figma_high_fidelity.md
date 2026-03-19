# Skill: Figma High Fidelity

## Descripcion
Creacion de disenos de alta fidelidad en Figma a partir de wireframes de
baja fidelidad del UX Agent. Aplica el design system completo (colores,
tipografia, espaciado, iconografia) para producir mockups pixel-perfect
listos para implementacion.

## Responsabilidades
- Transformar wireframes lo-fi en disenos hi-fi en Figma
- Aplicar tokens del design system a cada elemento
- Crear componentes reutilizables en la libreria de Figma
- Configurar Auto Layout para responsive
- Generar prototipos interactivos para validacion

## Estructura en Figma
```
Proyecto Figma
├── UX - Wireframes (pagina del UX Agent — NO modificar)
├── UI - High Fidelity (pagina del UI Agent)
│   ├── Section: Auth
│   │   ├── Login Page (desktop)
│   │   ├── Login Page (tablet)
│   │   ├── Login Page (mobile)
│   │   └── ...
│   ├── Section: Dashboard
│   └── ...
├── UI - Components (libreria de componentes)
│   ├── Buttons
│   ├── Inputs
│   ├── Cards
│   └── ...
└── UI - Design Tokens (pagina visual de tokens)
```

## Proceso de Creacion Hi-Fi
```
1. Leer wireframe spec WF-NNN y handoff HO-NNN del UX Agent
2. Crear frame en "UI - High Fidelity" con dimensiones correctas
3. Replicar layout del wireframe (estructura NO cambia)
4. Aplicar tokens de color a fondos, bordes, textos
5. Aplicar tipografia: font family, size, weight, line-height
6. Aplicar espaciado con Auto Layout (padding, gap)
7. Reemplazar placeholders con iconos reales
8. Reemplazar texto placeholder con contenido realista
9. Agregar sombras y elevacion segun jerarquia
10. Verificar contraste WCAG AA
11. Duplicar para tablet y mobile con ajustes responsive
12. Crear prototype connections para flujo interactivo
```

## Checklist de Calidad Hi-Fi
- [ ] Todos los colores son tokens del design system (no hex hardcoded)
- [ ] Tipografia usa la escala definida (no tamanos custom)
- [ ] Espaciado sigue la escala base (multiplos de 4px u 8px)
- [ ] Auto Layout configurado correctamente (no posiciones absolutas)
- [ ] Componentes usan instancias de la libreria (no duplicados)
- [ ] Estados de cada componente disenados (hover, focus, disabled, error)
- [ ] Contraste WCAG AA verificado para texto y elementos interactivos
- [ ] Contenido realista (no "Lorem ipsum")
- [ ] Responsive verificado en 3 breakpoints

## Reglas
1. NUNCA modificar la estructura del wireframe del UX Agent
2. Si se detecta un problema estructural, reportar al UX Agent via message bus
3. Cada elemento visual DEBE usar un token del design system
4. Componentes en Figma DEBEN ser instancias de la libreria compartida
5. Nombrar layers y frames consistentemente para inspeccion del Code Generator
6. Exportar assets (iconos, imagenes) en @1x, @2x, @3x y SVG
7. Cada pantalla hi-fi debe tener link al wireframe WF-NNN de origen

## Handoff al Code Generator
Los disenos en Figma + las specs CS-NNN son el input del Code Generator:
- Figma para referencia visual (como debe verse)
- CS-NNN para propiedades exactas (que tokens usar)
- El Code Generator no debe "interpretar" el diseno — debe implementar las specs
