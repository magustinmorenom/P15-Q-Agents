# Skill: Test Strategy

## Descripcion
Estrategia de testing de la fabrica de agentes. Define la piramide de
tests, responsabilidades de cada nivel, criterios de suficiencia, y
el proceso de QA end-to-end.

## Piramide de Tests
```
        /  E2E  \           ← Pocos, lentos, alto valor
       /----------\
      / Integration \       ← Moderados, velocidad media
     /----------------\
    /    Unit Tests     \   ← Muchos, rapidos, bajo costo
   /----------------------\
```

### Nivel 1: Unit Tests (70% del total)
- **Que testean**: logica de negocio aislada (servicios, validators, utils)
- **Que mockean**: repositorios, servicios externos, filesystem
- **Velocidad**: < 1 segundo por test
- **Responsable**: Code Generator escribe los basicos, Test Automation completa
- **Coverage target**: >= 80% de lineas

### Nivel 2: Integration Tests (20% del total)
- **Que testean**: endpoints de API, interaccion con DB, contratos
- **Que mockean**: solo servicios externos (no mockear DB)
- **Velocidad**: < 5 segundos por test
- **Setup**: test database con seed data
- **Coverage target**: 100% de endpoints documentados

### Nivel 3: E2E Tests (10% del total)
- **Que testean**: flujos completos de usuario en browser
- **Que mockean**: nada (sistema completo)
- **Velocidad**: < 30 segundos por test
- **Tool**: Playwright (Chromium, Firefox, WebKit)
- **Coverage target**: happy path de cada flujo critico

## Criterios de Suficiencia
Una historia se considera "QA complete" cuando:
1. Cada AC tiene al menos 1 test que lo verifica
2. Unit coverage del modulo >= 80%
3. Todos los endpoints nuevos tienen integration tests
4. El happy path del flujo tiene E2E test
5. Al menos 1 test negativo por AC

## Fuente de Verdad
```
Tests se ESCRIBEN desde:         NO desde:
├── Acceptance Criteria (PO)     ├── El codigo implementado
├── Contratos (Solution Arch)    ├── Comentarios del Code Generator
├── Business Rules (Analyst)     └── Suposiciones propias
└── User Flows (UX Agent)
```

## Proceso de QA
```
1. Code Generator entrega PR
2. Test Automation lee ACs y contratos (NO el codigo)
3. Genera tests desde ACs (Given-When-Then → arrange-act-assert)
4. Ejecuta tests contra la implementacion
5. Si tests pasan: QA approved
6. Si tests fallan: reportar al Code Generator con detalle
7. Code Generator corrige
8. Repetir desde paso 4
```

## Reglas
1. Los tests se derivan de los ACs, NUNCA del codigo
2. Si un test falla, es un bug en el codigo (no en el test)
3. Tests flaky se arreglan inmediatamente o se deshabilitan temporalmente
4. Regression suite se ejecuta completa antes de cada merge
5. Coverage nunca debe disminuir entre sprints
6. Tests E2E capturan screenshots y traces en cada fallo
7. Cada test tiene nombre descriptivo: "should [accion] when [condicion]"
