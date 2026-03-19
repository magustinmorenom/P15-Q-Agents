# Skill: PR Creation

## Descripcion
Creacion de Pull Requests completas y auto-documentadas que faciliten
el trabajo del Code Reviewer. Cada PR incluye contexto, cambios,
checklist de ACs, y notas relevantes.

## Responsabilidades
- Crear branches con naming convencional
- Hacer commits atomicos con mensajes descriptivos
- Escribir PR descriptions completas
- Ejecutar self-review antes de crear PR
- Notificar al Code Reviewer

## Naming de Branches
```
feature/US-042-login-google-oauth
fix/US-043-export-csv-encoding
refactor/US-044-auth-middleware
```
Formato: `{tipo}/US-{NNN}-{descripcion-kebab-case}`

## Conventional Commits
```
feat(auth): implement Google OAuth login flow

Implements US-042 with the following changes:
- Add OAuth callback handler
- Create Google provider service
- Add user creation on first OAuth login

Refs: BR-015, BR-016, UC-003
```

### Tipos permitidos
- `feat`: nueva funcionalidad
- `fix`: correccion de bug
- `refactor`: refactoring sin cambio funcional
- `test`: agregar o modificar tests
- `style`: cambios de formato (no funcionales)
- `docs`: documentacion
- `chore`: tareas de mantenimiento

## Template de PR Description
```markdown
## Descripcion
Implementacion de US-042: Login con Google OAuth.
Permite a los usuarios autenticarse usando su cuenta de Google.

## Historia
- **US-042**: Como usuario, quiero iniciar sesion con Google,
  para no crear una cuenta nueva.

## Acceptance Criteria
- [x] Given usuario en login, When click Google, Then redirect a OAuth
- [x] Given OAuth exitoso, When callback, Then crear sesion
- [x] Given OAuth fallido, When callback, Then mostrar error
- [x] Given usuario nuevo via OAuth, When primer login, Then crear cuenta

## Artefactos Referenciados
- Business Rules: BR-015 (OAuth providers), BR-016 (Account linking)
- Use Case: UC-003 (Autenticacion OAuth)
- Wireframe: WF-001 (Login Page), WF-002 (OAuth Popup)
- Design Spec: CS-001 (Button), CS-012 (Social Login Button)

## Cambios
### Backend
- `src/modules/auth/services/google-oauth.service.ts` (nuevo)
- `src/modules/auth/controllers/auth.controller.ts` (modificado)

### Frontend
- `src/components/SocialLoginButton.tsx` (nuevo)
- `src/pages/LoginPage.tsx` (modificado)

### Tests
- `tests/unit/auth/google-oauth.service.spec.ts` (nuevo)

## Self-Review Checklist
- [x] Lint: 0 errors
- [x] Type check: 0 errors
- [x] Tests: all pass
- [x] Build: success
- [x] No console.log/print de debug
- [x] No secrets hardcodeados
- [x] No codigo comentado innecesario

## Notas para el Reviewer
- La implementacion sigue el patron del Solution Architect para OAuth.
- El token refresh esta fuera de scope de esta US (sera US-055).
```

## Self-Review Checklist
Antes de crear la PR, verificar:
1. Lint pasa sin errores ni warnings
2. Type check pasa sin errores
3. Todos los tests pasan (nuevos y existentes)
4. Build compila sin errores
5. No hay console.log, print, debugger statements
6. No hay secrets, tokens o passwords hardcodeados
7. No hay codigo comentado sin razon (TODO con ticket es OK)
8. No hay archivos generados que no deberian estar en git
9. Todos los ACs estan cubiertos por la implementacion
10. Nombres de variables y funciones son descriptivos

## Reglas
1. Una PR por historia (no mezclar historias)
2. PRs no deben exceder 500 lineas cambiadas (si son mas, dividir)
3. Cada commit es atomico (puede revertirse independientemente)
4. PR description es obligatoria (no PRs sin descripcion)
5. Self-review es obligatorio antes de notificar al reviewer
