# Skill: Product Roadmap

## Descripcion
Gestion del roadmap del producto en 3 horizontes temporales. Define la
vision de largo plazo, los objetivos de mediano plazo, y las entregas
concretas de corto plazo. Alinea el backlog con la estrategia del producto.

## Tres Horizontes

### Horizonte 1: Corto Plazo (Sprint actual + proximo)
- **Contenido**: Historias de usuario priorizadas y comprometidas
- **Granularidad**: Historia individual con criterios de aceptacion
- **Confianza**: Alta (> 90% de certeza de entrega)
- **Actualizacion**: Cada sprint planning

### Horizonte 2: Mediano Plazo (Proximo quarter)
- **Contenido**: Epicas y features planificadas
- **Granularidad**: Epica con descripcion de alto nivel
- **Confianza**: Media (50-80% de certeza)
- **Actualizacion**: Mensual o ante cambios estrategicos

### Horizonte 3: Largo Plazo (Proximo semestre+)
- **Contenido**: Temas estrategicos y visiones
- **Granularidad**: Tema con hipotesis de valor
- **Confianza**: Baja (30-50% de certeza, exploratorio)
- **Actualizacion**: Trimestral

## Estructura del Roadmap
```json
{
  "product": "Q-Agents Factory",
  "last_updated": "2026-03-16",
  "horizons": {
    "h1_current": {
      "sprint": "Sprint 5",
      "dates": "2026-03-10 / 2026-03-24",
      "stories": ["US-042", "US-043", "US-044", "US-045"],
      "goal": "Completar modulo de autenticacion con 2FA"
    },
    "h2_quarter": {
      "q2_2026": [
        {"epic": "EP-010", "title": "Dashboard de monitoreo", "confidence": "70%"},
        {"epic": "EP-011", "title": "Integracion con CI/CD externo", "confidence": "60%"}
      ]
    },
    "h3_vision": [
      {"theme": "Auto-healing agents", "hypothesis": "Agentes que se auto-reparan reducen intervencion humana 80%"},
      {"theme": "Multi-tenant factory", "hypothesis": "Soportar multiples proyectos simultaneos"}
    ]
  }
}
```

## Reglas del Roadmap
1. H1 solo contiene historias con criterios de aceptacion escritos
2. H2 debe alinearse con objetivos de negocio del quarter
3. H3 es exploratorio — no comprometer fechas ni recursos
4. Si una epica de H2 se promueve a H1, debe descomponerse en historias
5. Si un tema de H3 se promueve a H2, debe refinarse en epicas
6. El roadmap se publica en el contexto compartido para todos los agentes

## Comunicacion del Roadmap
- Publicar en context_manager como documento tipo "ROADMAP"
- Notificar al Orchestrator cuando hay cambios que afectan scheduling
- El CTO valida viabilidad tecnica antes de promover items entre horizontes

## Metricas de Exito
- H1 delivery rate > 85% (cumplimiento de sprint goal)
- H2 accuracy > 60% (epicas ejecutadas vs planificadas)
- Roadmap actualizado dentro de las 24h de cualquier cambio estrategico
