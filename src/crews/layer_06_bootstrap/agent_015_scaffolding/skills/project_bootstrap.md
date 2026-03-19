# Skill: Project Bootstrap

## Descripcion
Generacion completa de la estructura base del proyecto desde cero.
A partir de las directivas del CTO (tech stack, convenciones) y el mapa
de modulos del Solution Architect, se crea un repositorio funcional donde
los Code Generators pueden empezar a implementar historias inmediatamente.

## Responsabilidades
- Crear estructura de directorios completa
- Generar todos los archivos de configuracion
- Configurar herramientas de desarrollo (linters, formatters, hooks)
- Inicializar git con commit semilla
- Verificar que el proyecto arranca sin errores

## Estructura Estandar del Proyecto
```
project-root/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml
│   │   └── cd.yml
│   ├── CODEOWNERS
│   └── dependabot.yml
├── docker/
│   ├── Dockerfile
│   ├── Dockerfile.dev
│   └── nginx.conf (si aplica)
├── src/
│   ├── modules/
│   │   ├── auth/
│   │   ├── dashboard/
│   │   └── ... (segun Solution Architect)
│   ├── shared/
│   │   ├── config/
│   │   ├── middleware/
│   │   ├── utils/
│   │   └── types/
│   └── main.ts (o equivalente)
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── scripts/
│   ├── setup.sh
│   ├── seed.sh
│   └── migrate.sh
├── docs/
│   └── architecture.md
├── docker-compose.yml
├── docker-compose.dev.yml
├── package.json (o pyproject.toml)
├── tsconfig.json (si TypeScript)
├── .eslintrc.json (o equivalente)
├── .prettierrc
├── .gitignore
├── .env.example
├── README.md
└── CONTRIBUTING.md
```

## Input
- Directivas del CTO: `{tech_stack, language, framework, database, conventions}`
- Mapa de modulos: `{modules: [{name, description, dependencies, contracts}]}`
- Templates base (si existen de proyectos anteriores)

## Output
- Repositorio completo con todos los archivos
- Git inicializado con commit "Initial project scaffold"
- Verificacion: `setup.sh` ejecuta sin errores
- Informe de estructura creada

## Reglas
1. Toda estructura sigue las convenciones del CTO (no improvisar)
2. Cada modulo del Solution Architect tiene su directorio
3. Los contratos (interfaces/types) se crean como archivos vacios con estructura
4. .env.example NUNCA contiene valores reales, solo keys con comentarios
5. .gitignore incluye: node_modules, __pycache__, .env, dist, coverage
6. README incluye: requisitos, instalacion, desarrollo, testing, deploy
7. docker-compose.dev.yml incluye hot-reload y volumes
8. El proyecto debe buildear y pasar lint en el estado inicial

## Ejemplo de Ejecucion
```
Input: {stack: "Node.js + TypeScript + PostgreSQL", modules: ["auth", "payments", "dashboard"]}

1. Crear estructura base con src/modules/{auth,payments,dashboard}
2. Generar package.json con dependencias: express, prisma, jest, etc.
3. Generar tsconfig.json con strict mode
4. Crear Dockerfile multi-stage (build + production)
5. Crear docker-compose con postgres + redis + app
6. Configurar ESLint + Prettier
7. Crear .pre-commit-config.yaml
8. Inicializar git + commit
9. Verificar: npm install && npm run build && npm run lint → OK
```
