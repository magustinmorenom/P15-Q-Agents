# Skill: Stack Evaluation

## Descripcion
Evaluacion sistematica del stack tecnologico del proyecto. Cada componente
se evalua contra criterios objetivos de madurez, rendimiento, ecosistema,
y compatibilidad antes de ser aprobado para uso en la fabrica.

## Criterios de Evaluacion

### 1. Madurez y Estabilidad
- Version >= 1.0 (no usar pre-release en produccion)
- Al menos 2 anos de existencia
- Maintainers activos (commits en ultimos 3 meses)
- Breaking changes manejables (changelog claro)
- Score: 1-10

### 2. Rendimiento
- Benchmarks publicados y verificables
- Rendimiento en escenarios relevantes para el proyecto
- Consumo de memoria aceptable
- Startup time aceptable
- Score: 1-10

### 3. Ecosistema
- Cantidad de plugins/extensiones disponibles
- Integraciones con otras herramientas del stack
- Documentacion oficial completa
- Comunidad activa (Stack Overflow, GitHub issues)
- Score: 1-10

### 4. Curva de Aprendizaje
- Documentacion de onboarding clara
- Ejemplos y tutoriales disponibles
- Conceptos familiares vs conceptos nuevos
- Tiempo estimado para ser productivo
- Score: 1-10

### 5. Costo
- Licencia compatible (MIT, Apache, BSD preferidas)
- Costo de infraestructura (cloud resources)
- Costo de mantenimiento (updates, patches)
- Score: 1-10

### 6. Seguridad
- Historial de vulnerabilidades (CVEs)
- Tiempo de respuesta a vulnerabilidades
- Security advisories activos
- Dependencias con vulnerabilidades conocidas
- Score: 1-10

## Stack Actual Aprobado
```
Backend:     Python 3.12 + FastAPI + Pydantic v2
AI/Agents:   CrewAI + LangChain (selectivo)
Database:    PostgreSQL 16 + pgvector
Cache:       Redis 7 (Streams para message bus)
Search:      pgvector (embeddings)
Testing:     pytest + pytest-asyncio + coverage
CI/CD:       GitHub Actions
Deploy:      Docker + docker-compose
LLM:         Claude Opus 4.6 + Claude Sonnet 4.6 (via Anthropic API)
```

## Proceso de Evaluacion
```
1. Technology Evaluator (agent_007) investiga opciones
2. CTO revisa evaluacion y aplica criterios del proyecto
3. CTO toma decision y documenta en ADR
4. Stack list se actualiza en context/standards/stack.md
5. Se notifica a todos los agentes afectados
```

## Reglas
1. No aprobar tecnologia sin evaluacion formal
2. No usar tecnologias en version alpha/beta en produccion
3. Cada componente del stack tiene un ADR asociado
4. Revision del stack completo cada quarter
5. Si una tecnologia tiene CVE critico sin fix, evaluar reemplazo inmediato

## Metricas de Exito
- 100% de componentes del stack con ADR
- 0 tecnologias sin licencia compatible
- Revision quarterly cumplida
- 0 CVEs criticos sin accion en > 7 dias
