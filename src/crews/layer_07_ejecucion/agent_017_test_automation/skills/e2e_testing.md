# Skill: E2E Testing

## Descripcion
Tests end-to-end con Playwright que validan flujos completos de usuario
en un browser real. Los E2E tests son la ultima linea de defensa antes
de deployear: si un flujo critico se rompe, se detecta aqui.

## Responsabilidades
- Escribir E2E tests para flujos criticos (UF-NNN)
- Ejecutar tests en multiples browsers
- Capturar evidencia en fallos (screenshots, traces)
- Mantener Page Object Model actualizado
- Manejar datos de test (seed, cleanup)

## Configuracion de Playwright
```typescript
// playwright.config.ts
export default defineConfig({
  testDir: './tests/e2e',
  timeout: 30000,
  retries: 1,
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } },
    { name: 'mobile', use: { ...devices['Pixel 5'] } },
  ],
});
```

## Page Object Model (POM)
Abstraer interacciones de cada pagina en una clase:
```typescript
// pages/login.page.ts
export class LoginPage {
  constructor(private page: Page) {}

  async goto() {
    await this.page.goto('/login');
  }

  async fillEmail(email: string) {
    await this.page.fill('[data-testid="email"]', email);
  }

  async fillPassword(password: string) {
    await this.page.fill('[data-testid="password"]', password);
  }

  async clickLogin() {
    await this.page.click('[data-testid="login-btn"]');
  }

  async login(email: string, password: string) {
    await this.fillEmail(email);
    await this.fillPassword(password);
    await this.clickLogin();
  }

  async getErrorMessage() {
    return this.page.textContent('[data-testid="error-message"]');
  }
}
```

## Estructura de un E2E Test
```typescript
import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/login.page';
import { DashboardPage } from '../pages/dashboard.page';

test.describe('Login Flow - UF-001', () => {
  let loginPage: LoginPage;
  let dashboardPage: DashboardPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
    dashboardPage = new DashboardPage(page);
  });

  /**
   * @ac AC-1: Login exitoso
   * @story US-042
   * @flow UF-001 (happy path)
   */
  test('should complete login flow successfully', async ({ page }) => {
    await loginPage.goto();
    await loginPage.login('user@test.com', 'password123');

    await expect(page).toHaveURL('/dashboard');
    await expect(dashboardPage.welcomeMessage).toBeVisible();
  });

  /**
   * @ac AC-3: Login fallido
   * @story US-042
   * @flow UF-001 (error path)
   */
  test('should show error for invalid credentials', async () => {
    await loginPage.goto();
    await loginPage.login('user@test.com', 'wrong');

    const error = await loginPage.getErrorMessage();
    expect(error).toContain('Credenciales invalidas');
  });
});
```

## Selectores
Prioridad de selectores (de mejor a peor):
1. `data-testid="xxx"` (estable, no cambia con UI)
2. `role` + `name` (accesibilidad, semantico)
3. `text` content (fragil si cambia el texto)
4. CSS class (fragil, cambia con estilos)

Regla: SIEMPRE usar `data-testid` para elementos interactivos.

## Manejo de Datos de Test
```typescript
test.beforeAll(async () => {
  // Seed: crear datos necesarios via API
  await api.post('/test/seed', { scenario: 'login' });
});

test.afterAll(async () => {
  // Cleanup: limpiar datos de test
  await api.post('/test/cleanup', { scenario: 'login' });
});
```

## Reglas
1. E2E tests cubren SOLO flujos criticos (no testear todo con E2E)
2. Usar Page Object Model SIEMPRE (no selectores inline)
3. Selectores: data-testid primero, role/name segundo
4. Screenshots automaticas en fallos (configurado en playwright.config)
5. Traces habilitadas en retry (para debugging)
6. Tests deben ser independientes (no depender de orden)
7. Seed data al inicio, cleanup al final
8. Timeout maximo por test: 30 segundos
