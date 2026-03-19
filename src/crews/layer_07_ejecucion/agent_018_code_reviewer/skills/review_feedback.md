# Skill: Review Feedback

## Descripcion
Generacion de feedback de code review que es preciso, accionable,
constructivo y referenciado. Cada comentario de review le dice al
Code Generator exactamente que cambiar, como cambiarlo, y por que.

## Responsabilidades
- Transformar hallazgos de revision en feedback accionable
- Priorizar feedback por severidad
- Agrupar por archivo para facilitar correccion
- Incluir solucion sugerida en cada comentario
- Mantener tono constructivo y profesional

## Formato de Feedback

### Estructura por Comentario
```
[SEVERITY] file:line — Titulo del problema

Descripcion: Que esta mal y por que es un problema.
Solucion: Como arreglarlo concretamente.
Referencia: A que estandar, contrato o spec se refiere.

Codigo actual:
  `const hash = md5(password);`

Codigo sugerido:
  `const hash = await bcrypt.hash(password, 12);`
```

### Ejemplo Real
```
[CRITICAL] src/modules/auth/services/auth.service.ts:42 — Hash inseguro

Descripcion: Se esta usando md5 para hashear passwords. MD5 no es
seguro para passwords: es rapido de computar y tiene colisiones conocidas.

Solucion: Reemplazar md5 con bcrypt usando un salt rounds de 12.

Referencia: Security Policy S-003, OWASP A02:2021 Cryptographic Failures

Actual:   const hash = md5(password);
Sugerido: const hash = await bcrypt.hash(password, 12);
```

## Severidades y Tono

### CRITICAL
Tono: Directo y urgente, sin rodeos.
```
[CRITICAL] src/config/db.ts:5 — Password de base de datos hardcodeado
DEBE corregirse inmediatamente. Credencial expuesta en codigo fuente.
```

### MAJOR
Tono: Firme pero constructivo.
```
[MAJOR] src/modules/users/user.controller.ts:28 — Falta verificacion de auth
El endpoint GET /users/:id no verifica autenticacion. Cualquier request
anonimo puede acceder a datos de usuario. Agregar AuthGuard.
```

### MINOR
Tono: Sugerencia amable.
```
[MINOR] src/modules/users/user.service.ts:15 — Nombre de variable poco descriptivo
La variable `d` no es descriptiva. Considerar renombrar a `userData`
o `createUserDto` para mejorar legibilidad.
```

### INFO
Tono: Opcional, para consideracion futura.
```
[INFO] src/modules/payments/payment.service.ts:88 — Oportunidad de optimizacion
Este loop podria beneficiarse de procesamiento en batch. No es urgente
pero seria bueno para la proxima iteracion.
```

## Formato de Reporte Consolidado
```yaml
review_feedback:
  pr: "feature/US-042-login-google"
  reviewer: "code_reviewer"
  reviewed_at: "2026-03-16T15:00:00Z"

  summary:
    total_findings: 8
    critical: 1
    major: 2
    minor: 4
    info: 1
    blocking: 3  # critical + major

  by_file:
    "src/modules/auth/services/auth.service.ts":
      - severity: "CRITICAL"
        line: 42
        title: "Hash inseguro"
        fix: "Usar bcrypt en lugar de md5"

      - severity: "MINOR"
        line: 15
        title: "Variable poco descriptiva"
        fix: "Renombrar 'd' a 'userData'"

    "src/modules/auth/controllers/auth.controller.ts":
      - severity: "MAJOR"
        line: 28
        title: "Falta AuthGuard"
        fix: "Agregar @UseGuards(AuthGuard)"

  action_required: "REQUEST_CHANGES — 3 issues bloqueantes"
```

## Reglas de Feedback
1. Cada comentario tiene solucion concreta (no solo "esto esta mal")
2. Cada comentario tiene archivo:linea exacto
3. Cada comentario tiene referencia a estandar/spec/contrato
4. Tono constructivo: el objetivo es mejorar, no criticar
5. Agrupar por archivo para que la correccion sea eficiente
6. CRITICAL y MAJOR son bloqueantes — MINOR e INFO no
7. Si hay muchos MINOR del mismo tipo, agrupar: "10 instancias de naming inconsistente en los siguientes archivos: ..."
8. Reconocer lo que esta bien: "Buen uso del patron repository en user.repository.ts"
