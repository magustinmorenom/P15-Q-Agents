# Skill: Navigation Map

## Descripcion
Definicion del sitemap completo y la estructura de navegacion del producto.
Incluye jerarquia de paginas, menu principal, breadcrumbs, navegacion
secundaria y busqueda global. Es la columna vertebral de la experiencia
de usuario.

## Responsabilidades
- Crear sitemap jerarquico completo
- Disenar navegacion principal y secundaria
- Definir reglas de breadcrumbs
- Configurar busqueda global
- Validar que todas las pantallas son accesibles

## Estructura del Sitemap
```yaml
sitemap:
  - path: "/"
    name: "Home / Dashboard"
    wireframe: "WF-010"
    level: 1
    children:
      - path: "/projects"
        name: "Proyectos"
        wireframe: "WF-020"
        level: 2
        children:
          - path: "/projects/:id"
            name: "Detalle Proyecto"
            wireframe: "WF-021"
            level: 3
```

## Reglas de Arquitectura de Informacion
1. Profundidad maxima: 3 niveles (mas de 3 dificulta la navegacion)
2. Ancho maximo del menu principal: 7 items (+/- 2 segun ley de Miller)
3. Cada pagina debe ser alcanzable en maximo 3 clicks desde la home
4. Las acciones mas frecuentes deben estar en nivel 1 o 2
5. Agrupar por modelo mental del usuario, no por estructura tecnica
6. Nombres de seccion: cortos (1-2 palabras), descriptivos, sin jerga tecnica

## Componentes de Navegacion

### Menu Principal (Top Nav)
```yaml
main_nav:
  - label: "Dashboard"
    icon: "home"
    path: "/"
    badge: null
  - label: "Proyectos"
    icon: "folder"
    path: "/projects"
    badge: "count_active"
  - label: "Equipo"
    icon: "users"
    path: "/team"
    badge: null
```

### Breadcrumbs
Reglas de generacion automatica:
- Siempre mostrar a partir de nivel 2
- Formato: Home > Seccion > Sub-seccion > Pagina actual
- Pagina actual no es clickeable
- Truncar nombres largos con ellipsis a 25 caracteres

### Sidebar
- Se muestra en nivel 2+ como navegacion de sub-seccion
- Items ordenados logicamente (no alfabeticamente)
- Indicar item activo con highlight visual
- Collapsable en mobile

### Busqueda Global
```yaml
search:
  searchable_entities:
    - type: "projects"
      fields: ["name", "description"]
      display: "{name} - {status}"
    - type: "users"
      fields: ["name", "email"]
      display: "{name} ({email})"
  min_query_length: 2
  max_results: 10
  shortcuts: ["Ctrl+K", "Cmd+K"]
```

## Validacion del Sitemap
Checklist obligatorio antes de entregar:
- [ ] Toda pantalla WF-NNN referenciada en un UF esta en el sitemap
- [ ] No hay paginas huerfanas (sin link entrante)
- [ ] Maximo 3 clicks para llegar a cualquier pagina
- [ ] Menu principal tiene entre 5 y 9 items
- [ ] Breadcrumbs funcionan correctamente para todas las rutas
- [ ] Busqueda global cubre las entidades principales

## Diagrama Mermaid del Sitemap
```mermaid
graph TD
    HOME[Dashboard /] --> PROJ[Proyectos /projects]
    HOME --> TEAM[Equipo /team]
    HOME --> SETTINGS[Config /settings]
    PROJ --> PROJ_DETAIL[Proyecto :id]
    PROJ_DETAIL --> BACKLOG[Backlog]
    PROJ_DETAIL --> SPRINTS[Sprints]
    TEAM --> MEMBERS[Miembros]
    TEAM --> ROLES[Roles]
```
