# Skill: Implementation Workflow

## Descripcion
Flujo de trabajo completo para implementar una historia de usuario desde
la lectura de contexto hasta la creacion del PR. Define el orden riguroso
de pasos que el Code Generator sigue para cada historia.

## Responsabilidades
- Definir el orden de pasos de implementacion
- Asegurar que ningun paso se omita
- Coordinar entre backend y frontend
- Verificar calidad antes de crear PR

## Flujo Completo
```
1. PREPARE  → Leer todo el contexto (obligatorio)
2. PLAN     → Definir orden de implementacion
3. BACKEND  → Implementar modelos, servicios, controllers
4. FRONTEND → Implementar componentes, paginas, estados
5. TEST     → Escribir tests unitarios desde ACs
6. VERIFY   → Lint + type-check + test + build
7. PR       → Crear branch, commits, PR description
8. NOTIFY   → Notificar al Code Reviewer
```

## Detalle por Fase

### Fase 1: PREPARE (Context Reading)
```
Leer desde context_manager:
├── US-NNN: historia con ACs
├── BR-NNN: business rules vinculadas
├── UC-NNN: use cases vinculados
├── WF-NNN: wireframes de pantallas
├── CS-NNN: design specs de componentes
├── Contratos: interfaces del Solution Architect
└── Codigo existente: modulos y tests actuales
```
Criterio de completitud: si falta alguno, solicitar antes de continuar.

### Fase 2: PLAN (Implementation Plan)
Decidir el orden basado en dependencias:
- Primero: modelos de datos (fundamento de todo)
- Segundo: repositorios (acceso a datos)
- Tercero: servicios (logica de negocio)
- Cuarto: controllers (endpoints)
- Quinto: componentes frontend
- Sexto: paginas que componen los componentes
- Septimo: integracion frontend-backend
- Octavo: tests

### Fase 3-4: BACKEND + FRONTEND
Ver skills especificas: backend_implementation.md, frontend_implementation.md

### Fase 5: TEST
- Un test por cada AC (Given-When-Then → arrange-act-assert)
- Tests de validaciones de negocio (de las BRs)
- Tests de edge cases: null, vacio, valores limite

### Fase 6: VERIFY
```bash
npm run lint        # 0 errors, 0 warnings
npm run type-check  # 0 errors
npm run test        # all pass
npm run build       # success
```
Si algo falla: corregir y repetir fase 6.

### Fase 7-8: PR + NOTIFY
Ver skill pr_creation.md

## Reglas Inquebrantables
1. NUNCA escribir codigo sin leer el contexto completo primero
2. NUNCA inventar funcionalidad fuera de las specs
3. NUNCA hardcodear valores que deberian ser tokens o configs
4. NUNCA dejar console.log/print de debug en el codigo
5. NUNCA crear PR sin que lint + tests + build pasen
6. SIEMPRE referenciar artefactos (US, BR, UC, WF, CS) en comentarios
7. SIEMPRE seguir patrones existentes del proyecto (consistencia)
8. Si algo no esta claro, preguntar al agente correspondiente via message bus
