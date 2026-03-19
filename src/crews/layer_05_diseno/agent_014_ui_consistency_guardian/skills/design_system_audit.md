# Skill: Design System Audit

## Descripcion
Auditoria completa del cumplimiento del design system en todos los
componentes implementados, tanto en Figma como en codigo. Verifica
que los tokens se usen correctamente, que no haya valores hardcodeados,
y que todos los componentes cumplan con las specs.

## Responsabilidades
- Verificar uso correcto de tokens en todo el sistema
- Detectar valores hardcodeados que deberian ser tokens
- Verificar compliance de componentes con sus specs CS-NNN
- Verificar accesibilidad (contraste WCAG AA)
- Generar score de compliance

## Categorias de Auditoria

### 1. Auditoria de Color
```yaml
checks:
  - name: "token_usage"
    description: "Todos los colores usan tokens del design system"
    severity: "critical"
    pattern: "Buscar hex colors (#NNNNNN) en CSS/code que no sean tokens"

  - name: "semantic_correctness"
    description: "Colores semanticos se usan para su proposito"
    severity: "warning"
    examples:
      correct: "Error message con color.semantic.error (#EF4444)"
      incorrect: "Error message con color.primary.600 (#2563EB)"

  - name: "contrast_ratio"
    description: "Texto sobre fondo cumple WCAG AA (4.5:1)"
    severity: "critical"
    tool: "Calcular ratio entre text-color y background-color"
```

### 2. Auditoria de Tipografia
```yaml
checks:
  - name: "font_family"
    description: "Solo font families del design system"
    severity: "critical"
    allowed: ["Inter", "JetBrains Mono", "system-ui"]

  - name: "font_size_scale"
    description: "Font sizes en la escala definida"
    severity: "warning"
    allowed: ["0.75rem", "0.875rem", "1rem", "1.125rem", "1.25rem",
              "1.5rem", "1.875rem", "2.25rem"]
    violation: "font-size: 0.9375rem (15px) — no esta en la escala"

  - name: "line_length"
    description: "Lineas de texto no exceden 75 caracteres"
    severity: "info"
```

### 3. Auditoria de Espaciado
```yaml
checks:
  - name: "spacing_scale"
    description: "Padding y margin usan la escala base"
    severity: "warning"
    allowed_multiples: 4  # multiplos de 4px
    violation_example: "padding: 13px — no es multiplo de 4"

  - name: "consistent_gaps"
    description: "Gaps entre elementos similares son consistentes"
    severity: "warning"
```

### 4. Auditoria de Componentes
```yaml
checks:
  - name: "spec_exists"
    description: "Todo componente implementado tiene spec CS-NNN"
    severity: "critical"

  - name: "spec_compliance"
    description: "Implementacion coincide con spec"
    severity: "critical"
    compare: "Cada propiedad en CS-NNN vs implementacion"

  - name: "all_states"
    description: "Todos los estados documentados estan implementados"
    severity: "warning"
    states: ["default", "hover", "focus", "active", "disabled"]
```

## Score de Compliance
```
compliance_score = (
  color_compliance * 0.25 +
  typography_compliance * 0.20 +
  spacing_compliance * 0.15 +
  component_compliance * 0.25 +
  accessibility_compliance * 0.15
) * 100
```

### Umbrales
- >= 95%: Excelente — aprobado
- 85-94%: Aceptable con warnings
- 70-84%: Requiere correccion antes de delivery
- < 70%: Bloqueo hasta correccion

## Reglas
1. Auditoria se ejecuta despues de cada delivery
2. Violations CRITICAL bloquean el avance
3. Violations WARNING se reportan pero no bloquean (maximo 10 warnings)
4. Si hay mas de 10 warnings, se convierte en bloqueo
5. Mantener historial de auditorias para tracking de mejora
6. El UI Agent recibe el reporte para corregir violations
