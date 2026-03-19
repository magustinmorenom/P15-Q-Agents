# Skill: Frontend Implementation

## Descripcion
Implementacion de la capa frontend de una historia de usuario. Incluye
componentes de UI, paginas, estados, conexion con API, y manejo de
estados visuales. Sigue estrictamente los wireframes del UX Agent y
las design specs del UI Agent.

## Responsabilidades
- Implementar componentes segun specs CS-NNN
- Construir paginas segun wireframes WF-NNN
- Conectar con backend API
- Manejar estados: loading, error, empty, success
- Aplicar tokens del design system (no hardcodear)

## Arquitectura Frontend
```
src/
├── components/           # Componentes reutilizables (CS-NNN)
│   ├── ui/              # Componentes base (Button, Input, Card)
│   └── features/        # Componentes de feature (LoginForm, UserCard)
├── pages/               # Paginas (WF-NNN)
│   ├── auth/
│   └── dashboard/
├── hooks/               # Custom hooks
│   ├── useAuth.ts
│   └── useFetch.ts
├── services/            # API client
│   └── api.ts
├── stores/              # State management
│   └── auth.store.ts
├── styles/              # Tokens y globals
│   ├── tokens.css       # CSS custom properties del design system
│   └── globals.css
└── types/               # Types compartidos
```

## Implementacion de Componente (CS-NNN → Codigo)
```tsx
// Leer CS-001 Button spec y traducir a componente

interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  loading?: boolean;
  iconLeft?: React.ReactNode;
  iconRight?: React.ReactNode;
  children: React.ReactNode;
  onClick?: () => void;
}

export function Button({
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
  children,
  onClick,
  ...props
}: ButtonProps) {
  return (
    <button
      className={cn(styles.button, styles[variant], styles[size])}
      disabled={disabled || loading}
      aria-busy={loading}
      onClick={onClick}
      {...props}
    >
      {loading && <Spinner size={size} />}
      {children}
    </button>
  );
}
```

## Tokens del Design System en CSS
```css
/* NUNCA hardcodear valores — usar tokens */
:root {
  --color-primary-600: #2563EB;
  --color-primary-700: #1D4ED8;
  --font-size-base: 1rem;
  --spacing-4: 1rem;
  --radius-md: 0.375rem;
}

.button-primary {
  background: var(--color-primary-600);
  border-radius: var(--radius-md);
  padding: var(--spacing-2) var(--spacing-4);
  font-size: var(--font-size-base);
}

.button-primary:hover {
  background: var(--color-primary-700);
}
```

## Manejo de Estados
Toda pantalla y componente que consume datos debe manejar 4 estados:
```tsx
function UserList() {
  const { data, isLoading, error } = useFetch('/api/users');

  if (isLoading) return <Skeleton count={5} />;     // Loading
  if (error) return <ErrorMessage error={error} />;  // Error
  if (!data?.length) return <EmptyState />;          // Empty
  return <UserTable users={data} />;                  // Success
}
```

## Reglas
1. TODOS los valores visuales usan tokens CSS variables (no hex, no px magicos)
2. Componentes siguen la spec CS-NNN al 100%
3. Layout sigue el wireframe WF-NNN al 100%
4. Siempre manejar 4 estados: loading, error, empty, success
5. Accesibilidad: ARIA roles, keyboard navigation, contraste
6. Responsive: funcionar en 3 breakpoints (desktop, tablet, mobile)
7. No business logic en componentes — delegarla a hooks/services
