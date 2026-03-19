# Skill: Design System

## Descripcion
Creacion y mantenimiento del design system completo del producto.
El design system es el conjunto de tokens, reglas y componentes que
garantizan coherencia visual en toda la aplicacion. Es la fuente unica
de verdad para cualquier decision visual.

## Responsabilidades
- Definir todos los tokens de diseno (colores, tipografia, espaciado, etc.)
- Mantener versionado del design system
- Exportar tokens en multiples formatos (JSON, YAML, CSS)
- Sincronizar con Figma
- Notificar cambios a Code Generator y UI Consistency Guardian

## Estructura de Tokens
```json
{
  "color": {
    "primary": {
      "50": "#EFF6FF",
      "100": "#DBEAFE",
      "500": "#3B82F6",
      "600": "#2563EB",
      "900": "#1E3A8A"
    },
    "semantic": {
      "success": "#10B981",
      "warning": "#F59E0B",
      "error": "#EF4444",
      "info": "#3B82F6"
    },
    "neutral": {
      "0": "#FFFFFF",
      "50": "#F9FAFB",
      "100": "#F3F4F6",
      "500": "#6B7280",
      "900": "#111827"
    }
  },
  "typography": {
    "fontFamily": {
      "heading": "Inter, system-ui, sans-serif",
      "body": "Inter, system-ui, sans-serif",
      "mono": "JetBrains Mono, monospace"
    },
    "fontSize": {
      "xs": "0.75rem",
      "sm": "0.875rem",
      "base": "1rem",
      "lg": "1.125rem",
      "xl": "1.25rem",
      "2xl": "1.5rem",
      "3xl": "1.875rem",
      "4xl": "2.25rem"
    }
  },
  "spacing": {
    "0": "0",
    "1": "0.25rem",
    "2": "0.5rem",
    "3": "0.75rem",
    "4": "1rem",
    "6": "1.5rem",
    "8": "2rem",
    "12": "3rem",
    "16": "4rem"
  },
  "borderRadius": {
    "none": "0",
    "sm": "0.125rem",
    "md": "0.375rem",
    "lg": "0.5rem",
    "xl": "0.75rem",
    "full": "9999px"
  },
  "shadow": {
    "sm": "0 1px 2px rgba(0,0,0,0.05)",
    "md": "0 4px 6px rgba(0,0,0,0.1)",
    "lg": "0 10px 15px rgba(0,0,0,0.1)",
    "xl": "0 20px 25px rgba(0,0,0,0.1)"
  }
}
```

## Reglas
1. Todo valor visual DEBE ser un token — no magic numbers
2. Tokens son la fuente de verdad, no los valores en Figma
3. Cambiar un token actualiza todas las instancias
4. Cada cambio de token incrementa version del design system
5. Notificar al UI Consistency Guardian tras cada cambio
6. Mantener backward compatibility: deprecar antes de eliminar
7. Contraste minimo WCAG AA: 4.5:1 para texto, 3:1 para UI

## Versionado
- Major: cambios que rompen (ej: eliminar un color primario)
- Minor: nuevos tokens o variantes
- Patch: ajustes de valores existentes
- Formato: v{major}.{minor}.{patch}
