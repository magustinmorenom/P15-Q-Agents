# Skill: AC to Tests

## Descripcion
Conversion sistematica de Acceptance Criteria (Given-When-Then) en
test cases ejecutables. Cada AC se traduce en uno o mas tests
automatizados que verifican exactamente lo que el PO especifico.

## Responsabilidades
- Parsear ACs en formato Given-When-Then
- Generar test cases con arrange-act-assert
- Agregar tests de edge cases derivados
- Mantener trazabilidad AC → test

## Mapping AC → Test

### Estructura de un AC
```
Given [precondicion/contexto]
When [accion del usuario o sistema]
Then [resultado esperado]
```

### Traduccion a Test
```
Given → arrange (setup de datos, mocks, estado inicial)
When  → act (llamar funcion, hacer request, interactuar con UI)
Then  → assert (verificar resultado, estado, side effects)
```

## Ejemplo Completo

### AC del PO
```
AC-1: Given el usuario esta en la pagina de login
      When ingresa email y password validos y hace click en "Iniciar sesion"
      Then es redirigido al dashboard con sesion activa
```

### Unit Test (servicio)
```typescript
describe('AuthService', () => {
  it('should authenticate user with valid credentials', async () => {
    // Arrange (Given)
    const mockUser = createMockUser({ email: 'test@mail.com', password: 'hashed' });
    userRepo.findByEmail.mockResolvedValue(mockUser);
    bcrypt.compare.mockResolvedValue(true);

    // Act (When)
    const result = await authService.login({
      email: 'test@mail.com',
      password: 'valid123'
    });

    // Assert (Then)
    expect(result.token).toBeDefined();
    expect(result.user.email).toBe('test@mail.com');
  });
});
```

### Integration Test (API)
```typescript
describe('POST /auth/login', () => {
  it('should return 200 with token for valid credentials', async () => {
    // Arrange
    await seedUser({ email: 'test@mail.com', password: 'valid123' });

    // Act
    const response = await request(app)
      .post('/auth/login')
      .send({ email: 'test@mail.com', password: 'valid123' });

    // Assert
    expect(response.status).toBe(200);
    expect(response.body.token).toBeDefined();
    expect(response.body.user.email).toBe('test@mail.com');
  });
});
```

### E2E Test (Playwright)
```typescript
test('should login and redirect to dashboard', async ({ page }) => {
  // Arrange (Given)
  await page.goto('/login');

  // Act (When)
  await page.fill('[data-testid="email"]', 'test@mail.com');
  await page.fill('[data-testid="password"]', 'valid123');
  await page.click('[data-testid="login-btn"]');

  // Assert (Then)
  await expect(page).toHaveURL('/dashboard');
  await expect(page.locator('[data-testid="user-menu"]')).toBeVisible();
});
```

## Tests Derivados Automaticos
Para cada AC, generar tambien:
1. **Test negativo**: que pasa cuando la condicion no se cumple
2. **Test de borde**: valores limite (string vacio, null, max length)
3. **Test de error**: que pasa cuando el sistema falla

### Del AC-1 anterior, derivar:
```
- Should return 401 for invalid password (negativo)
- Should return 400 for empty email (borde)
- Should return 400 for malformed email (borde)
- Should return 500 when database is unavailable (error)
- Should lock account after 3 failed attempts (BR derivada)
```

## Trazabilidad
Cada test DEBE referenciar el AC que verifica:
```typescript
/**
 * @ac AC-1: Login exitoso con credenciales validas
 * @story US-042
 */
it('should authenticate user with valid credentials', ...);
```

## Reglas
1. Cada AC genera MINIMO 1 test (happy path)
2. Cada AC genera IDEALMENTE 3+ tests (happy + negativo + borde)
3. El test se escribe ANTES de ver el codigo (test-first mentality)
4. Si el test falla, el codigo tiene un bug (no el test)
5. Tests nombrados descriptivamente: "should [resultado] when [condicion]"
6. Trazabilidad obligatoria: @ac, @story en cada test
