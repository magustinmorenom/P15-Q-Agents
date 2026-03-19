# Skill: Gap Analysis

## Descripcion
Analisis sistematico de artefactos de requerimientos para detectar
requisitos faltantes, edge cases no cubiertos, y ambiguedades. Cada gap
encontrado se documenta con pregunta sugerida para resolverlo.

## Tipos de Gaps

### 1. Requisito Faltante (MISSING)
Funcionalidad necesaria pero no documentada.
```
Ejemplo: Historia de login no menciona "olvidaste tu password"
Gap: "No hay funcionalidad de recuperacion de password documentada"
Pregunta: "Como debe funcionar la recuperacion de password?"
```

### 2. Edge Case No Cubierto (EDGE_CASE)
Escenario atipico que puede ocurrir pero no esta documentado.
```
Ejemplo: Historia de registro no cubre "que pasa si el email ya existe"
Gap: "No se documenta el comportamiento cuando el email ya esta registrado"
Pregunta: "Que debe mostrar el sistema si el email ya esta en uso?"
```

### 3. Ambiguedad (AMBIGUOUS)
Texto que puede interpretarse de mas de una forma.
```
Ejemplo: "El sistema debe responder rapido"
Gap: "'Rapido' es ambiguo — no hay metrica definida"
Pregunta: "Cual es el tiempo de respuesta maximo aceptable? (ej: 200ms)"
```

### 4. Dato Faltante (MISSING_DATA)
Campo o formato no especificado.
```
Ejemplo: Historia dice "el usuario ingresa sus datos" sin detallar cuales
Gap: "No se especifican los campos del formulario de registro"
Pregunta: "Que campos son necesarios? Cuales son obligatorios?"
```

### 5. Regla Incompleta (INCOMPLETE_RULE)
Regla de negocio que no cubre todos los casos.
```
Ejemplo: BR dice "SI el monto > 1000 ENTONCES requiere aprobacion" pero
no dice que pasa SI monto <= 1000
Gap: "La regla no especifica el caso SINO (monto <= 1000)"
Pregunta: "Las transacciones <= 1000 se aprueban automaticamente?"
```

## Checklist de Analisis por Artefacto

### Historia de Usuario
- [ ] Tiene criterios de aceptacion?
- [ ] Cubre el happy path?
- [ ] Cubre al menos 1 caso de error?
- [ ] Especifica datos de entrada y salida?
- [ ] Define quien tiene permiso?
- [ ] Es testeable (criterios medibles)?
- [ ] Tamano <= L? (si es XL, flag para descomponer)

### Regla de Negocio
- [ ] Tiene caso SINO completo?
- [ ] Excepciones documentadas?
- [ ] Valores limite definidos (min, max)?
- [ ] Condiciones son medibles (no ambiguas)?
- [ ] No contradice otra regla?

### Caso de Uso
- [ ] Tiene camino alternativo?
- [ ] Tiene al menos 1 excepcion?
- [ ] Precondiciones completas?
- [ ] Postcondiciones definidas?
- [ ] Mensajes de error especificos (no genericos)?

## Formato de Gap
```json
{
  "gap_id": "GAP-042-003",
  "module": "autenticacion",
  "location": "US-042 (Login con 2FA)",
  "type": "EDGE_CASE",
  "severity": "HIGH",
  "description": "No se documenta que pasa si el usuario pierde acceso al dispositivo 2FA",
  "suggested_question": "Como recupera acceso un usuario que perdio su dispositivo de 2FA?",
  "blocks_development": true
}
```

## Severidad de Gaps
- **CRITICAL**: Bloquea desarrollo — no se puede implementar sin resolver
- **HIGH**: No bloquea pero genera riesgo alto de re-work
- **MEDIUM**: Se puede implementar con supuestos, pero deberia resolverse
- **LOW**: Nice to have, no bloquea ni genera riesgo significativo

## Reglas
1. Todo gap debe tener una pregunta sugerida para resolverlo
2. Gaps CRITICAL y HIGH se envian al Functional Analyst inmediatamente
3. No marcar como gap algo que ya esta documentado en otro artefacto
4. Verificar contra vector_search antes de reportar (evitar duplicados)
5. Cada analisis produce un reporte guardado en context/modules/{mod}/gaps/

## Metricas de Exito
- > 90% de gaps detectados antes de que lleguen a desarrollo
- 100% de gaps con pregunta sugerida
- < 10% de falsos positivos (cosas marcadas como gap que no lo eran)
