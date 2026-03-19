# Skill: Scaffolding Standards

## Descripcion
Definicion de la estructura estandar para cada tipo de componente del
proyecto. Los estandares aseguran consistencia entre modulos y facilitan
la navegacion del codebase por parte de todos los agentes.

## Estructura de un Agente
```
src/crews/<layer>/<agent_name>/
    __init__.py
    crew.py                  # @CrewBase class
    config/
        agents.yaml          # role, goal, backstory
        tasks.yaml           # task definitions
    skills/
        <skill_name>.md      # skill documentation
    tests/
        test_crew.py         # unit tests for the crew
        test_tasks.py        # unit tests for tasks
```

## Estructura de un Modulo de Negocio
```
context/modules/<module_name>/
    README.md                # Overview del modulo
    user_stories/
        US-NNN.md            # Historias de usuario
    business_rules/
        BR-NNN.md            # Reglas de negocio
    use_cases/
        UC-NNN.md            # Casos de uso
    acceptance_criteria/
        AC-NNN.md            # Criterios de aceptacion
    gaps/
        GAP-NNN.md           # Gaps detectados
    decisions/
        ADR-NNN.md           # Decisiones del modulo
```

## Estructura de una API
```
src/api/routers/<domain>/
    __init__.py
    router.py                # FastAPI router
    schemas.py               # Pydantic request/response models
    service.py               # Business logic
    dependencies.py          # Dependency injection
    tests/
        test_router.py       # API endpoint tests
        test_service.py      # Service unit tests
```

## Naming Conventions
```
Archivos:     snake_case.py
Clases:       PascalCase
Funciones:    snake_case
Variables:    snake_case
Constantes:   UPPER_SNAKE_CASE
Agentes:      agent_NNN_name
Layers:       layer_NN_name
Tests:        test_<module>.py
```

## Archivo crew.py Estandar
Cada crew.py debe seguir este template exacto:
```python
from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from src.infrastructure.llm_config import get_opus_llm  # o get_sonnet_llm

@CrewBase
class AgentNameCrew:
    """Agent #NNN — Name"""
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def agent_name(self) -> Agent:
        return Agent(config=..., llm=..., tools=[...])

    @task
    def main_task(self) -> Task:
        return Task(config=self.tasks_config["main_task"])

    @crew
    def crew(self) -> Crew:
        return Crew(agents=self.agents, tasks=self.tasks, ...)
```

## Reglas
1. Toda estructura nueva debe seguir el scaffolding definido
2. No crear archivos fuera de las convenciones sin ADR que lo justifique
3. El agente Scaffolding (agent_015) genera estructura automaticamente
4. Code Review (agent_018) verifica adherencia a scaffolding
5. Drift Audit (agent_022) detecta desviaciones

## Metricas de Exito
- 100% de componentes siguen la estructura estandar
- 0 archivos huerfanos (fuera de la estructura)
- Scaffolding generado automaticamente por agent_015
