# Skill: PR Review Checklist

## Descripcion
Checklist exhaustivo para revision de Pull Requests. Cubre todas las
dimensiones de calidad que el Code Reviewer evalua en cada PR.

## Responsabilidades
- Ejecutar el checklist completo en cada PR
- No omitir ninguna dimension (aunque el PR sea pequeno)
- Documentar el resultado de cada check
- Priorizar hallazgos por severidad

## Checklist de Revision

### 1. PR Description (Meta)
- [ ] PR tiene titulo descriptivo con referencia a US-NNN
- [ ] Descripcion incluye resumen del cambio
- [ ] ACs listados con checklist
- [ ] Artefactos referenciados (BR, UC, WF, CS)
- [ ] Self-review checklist completado por el Code Generator

### 2. Compliance con Historia (Funcional)
- [ ] Todos los ACs estan implementados
- [ ] Business Rules vinculadas estan codificadas con comentario `// BR-NNN`
- [ ] Flujo principal (happy path) funciona
- [ ] Flujos de error estan manejados
- [ ] Edge cases mencionados en ACs estan cubiertos

### 3. Arquitectura
- [ ] Patron de capas respetado (controller → service → repository)
- [ ] Contratos del Solution Architect implementados correctamente
- [ ] Interfaces y tipos coinciden con el contrato
- [ ] No hay imports circulares
- [ ] Dependencias entre modulos siguen el mapa del SA
- [ ] No hay logica de negocio en controllers
- [ ] No hay acceso directo a DB fuera de repositorios

### 4. Estandares de Codigo
- [ ] Naming conventions seguidas (camelCase, PascalCase, etc.)
- [ ] Funciones <= 30 lineas
- [ ] Archivos <= 300 lineas
- [ ] Parametros <= 3 por funcion
- [ ] Nesting <= 3 niveles
- [ ] No hay codigo duplicado (DRY)
- [ ] No hay magic numbers (usar constantes)
- [ ] No hay codigo comentado sin razon
- [ ] No hay console.log/print de debug
- [ ] Comentarios explican "por que", no "que"

### 5. Seguridad
- [ ] No hay secrets hardcodeados (passwords, tokens, API keys)
- [ ] Inputs validados y sanitizados
- [ ] Queries parametrizadas (no string concatenation para SQL)
- [ ] XSS protegido (output encoding)
- [ ] Auth verificado en endpoints protegidos
- [ ] Authz verificado (permisos por rol)
- [ ] No hay IDOR (verificar ownership de recursos)
- [ ] Rate limiting en endpoints publicos
- [ ] CORS configurado correctamente

### 6. Performance
- [ ] No hay N+1 queries (usar eager loading/joins)
- [ ] Queries complejas tienen indices
- [ ] No hay operaciones sync bloqueantes en hot path
- [ ] Paginacion en endpoints que retornan listas
- [ ] Cache donde es apropiado
- [ ] No hay memory leaks (event listeners, subscriptions)

### 7. Tests
- [ ] Cada AC tiene al menos 1 test
- [ ] Coverage del modulo >= 80%
- [ ] Tests con assertions significativas (no solo "runs without error")
- [ ] Tests de error/edge cases presentes
- [ ] Tests son independientes (no dependen de orden)
- [ ] Mocks apropiados (no mockear lo que se testea)

### 8. Design System (Frontend)
- [ ] Componentes usan tokens del DS (no valores hardcoded)
- [ ] Componentes siguen specs CS-NNN
- [ ] Todos los estados implementados (hover, focus, disabled, error)
- [ ] Responsive funciona en 3 breakpoints
- [ ] Accesibilidad: ARIA roles, keyboard nav, contraste

## Resultado del Checklist
```json
{
  "pr": "feature/US-042-login-google",
  "reviewer": "code_reviewer",
  "checks": {
    "description": "PASS",
    "functional": "PASS",
    "architecture": "PASS",
    "standards": "WARN (2 minor issues)",
    "security": "PASS",
    "performance": "PASS",
    "tests": "PASS",
    "design_system": "PASS"
  },
  "overall": "PASS with 2 minor suggestions"
}
```

## Reglas
1. Ejecutar TODOS los checks — no omitir secciones
2. Documentar cada check como PASS, WARN o FAIL
3. FAIL en Security o Architecture → REQUEST_CHANGES o REJECT
4. WARN acumulados (>5) → REQUEST_CHANGES
5. Ser exhaustivo pero eficiente: < 1 hora por PR
