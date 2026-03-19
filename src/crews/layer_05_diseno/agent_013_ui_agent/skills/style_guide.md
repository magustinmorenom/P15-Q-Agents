# Skill: Style Guide

## Descripcion
Documentacion completa del style guide del producto. Define no solo QUE
tokens usar, sino CUANDO, POR QUE y COMO usarlos correctamente. Incluye
principios, patrones, ejemplos de uso correcto e incorrecto, y reglas
de accesibilidad.

## Responsabilidades
- Documentar principios de diseno del producto
- Definir reglas de uso para cada categoria de token
- Crear ejemplos visuales de uso correcto e incorrecto
- Documentar patrones de layout e interaccion
- Mantener actualizado con cada cambio del design system

## Estructura del Style Guide

### 1. Principios de Diseno
```yaml
principles:
  - name: "Claridad"
    description: "Cada elemento tiene un proposito claro y visible"
    example: "Botones de accion principal siempre visibles, nunca ocultos en menus"

  - name: "Consistencia"
    description: "Elementos iguales se ven y comportan igual en toda la app"
    example: "Todos los botones primarios usan el mismo color y tamano"

  - name: "Eficiencia"
    description: "El usuario logra su objetivo con el minimo esfuerzo"
    example: "Formularios pre-llenan datos conocidos, validacion inline"

  - name: "Feedback"
    description: "Toda accion del usuario tiene respuesta visual inmediata"
    example: "Loading spinner al enviar formulario, toast de confirmacion"
```

### 2. Guia de Colores
Para cada color del design system:
- Cuando usarlo (contexto apropiado)
- Cuando NO usarlo (anti-patrones)
- Combinaciones permitidas (fondo + texto)
- Ratio de contraste verificado

```yaml
color_usage:
  primary_600:
    use_for: "CTAs principales, links, elementos interactivos activos"
    never_for: "Fondos de seccion, texto de parrafo, bordes decorativos"
    contrast_on_white: "4.56:1 (AA pass)"
```

### 3. Guia de Tipografia
```yaml
typography_hierarchy:
  h1:
    use_for: "Titulo principal de pagina (1 por pagina)"
    size: "4xl (2.25rem)"
    weight: "bold"
    color: "neutral.900"
    max_per_page: 1

  h2:
    use_for: "Secciones principales dentro de la pagina"
    size: "2xl (1.5rem)"
    weight: "semibold"
    color: "neutral.900"

  body:
    use_for: "Texto de parrafo, descripciones, contenido general"
    size: "base (1rem)"
    weight: "regular"
    color: "neutral.700"
    max_line_length: "75 caracteres"
```

### 4. Do's and Don'ts
```yaml
dos_and_donts:
  - category: "Botones"
    do: "Un solo boton primario visible por pantalla"
    dont: "Tres botones primarios compitiendo por atencion"

  - category: "Colores"
    do: "Usar rojo solo para errores y acciones destructivas"
    dont: "Usar rojo como color decorativo o de acento"

  - category: "Espaciado"
    do: "Usar la escala de spacing para margenes y padding"
    dont: "Usar valores arbitrarios como 13px o 7px"
```

## Reglas
1. El style guide es documentacion viva — se actualiza con cada cambio
2. Todo principio tiene al menos un ejemplo concreto
3. Todo "Don't" tiene su "Do" correspondiente
4. Accesibilidad WCAG AA es requisito minimo, no aspiracional
5. El style guide es la referencia final en caso de duda visual
6. Revisar y actualizar al menos una vez por sprint
7. El UI Consistency Guardian usa el style guide como baseline de auditoria
