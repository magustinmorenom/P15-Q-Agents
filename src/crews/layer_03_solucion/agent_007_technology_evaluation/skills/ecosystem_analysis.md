# Skill: Ecosystem Analysis

## Descripcion
Analisis del ecosistema de una tecnologia: comunidad, adopcion empresarial,
paquetes disponibles, soporte, y tendencias de uso. Complementa la
evaluacion tecnica con datos de contexto del mercado.

## Dimensiones del Ecosistema

### 1. Comunidad
- **GitHub**: Stars, forks, contributors, issues (open vs closed ratio)
- **Stack Overflow**: Preguntas taggeadas, tasa de respuesta, respuestas aceptadas
- **Discord/Slack**: Tamano del canal oficial, actividad reciente
- **Conferencias**: Presencia en PyCon, EuroPython, etc.

Score:
```
Stars > 20k: 10   |  SO questions > 50k: 10
Stars > 10k: 8    |  SO questions > 20k: 8
Stars > 5k:  6    |  SO questions > 5k:  6
Stars > 1k:  4    |  SO questions > 1k:  4
Stars < 1k:  2    |  SO questions < 1k:  2
```

### 2. Adopcion Empresarial
- Empresas conocidas que usan la tecnologia (case studies publicos)
- Tamano de las empresas (startup, mid-market, enterprise)
- Industrias representadas
- Hay soporte enterprise disponible?

### 3. Paquetes y Extensiones
- **PyPI packages** que dependen de la tecnologia (para Python)
- **Plugins oficiales** mantenidos por el equipo core
- **Integraciones** con otras herramientas del stack
- **Templates/Starters** disponibles

### 4. Documentacion
- Documentacion oficial completa?
- Tutoriales y guias de inicio rapido?
- API reference actualizada?
- Ejemplos para casos de uso comunes?
- Changelog y migration guides?

Score:
```
10: Docs completas + tutorials + API ref + ejemplos + changelog
8:  Docs completas + tutorials + API ref
6:  Docs basicas + API ref
4:  Docs incompletas
2:  Solo README
```

### 5. Tendencia de Adopcion
- **npm trends / PyPI downloads**: Tendencia ultimos 12 meses
- **Google Trends**: Interes relativo
- **GitHub activity**: Commits/mes, PRs mergeados
- **Job postings**: Demanda en el mercado laboral

Score:
```
10: Crecimiento fuerte (> 30% YoY)
8:  Crecimiento moderado (10-30% YoY)
6:  Estable (< 10% variacion)
4:  Declive leve (< -10% YoY)
2:  Declive fuerte (< -30% YoY)
```

## Formato de Output
```json
{
  "technology": "FastAPI",
  "analysis_date": "2026-03-16",
  "community": {
    "github_stars": 72000,
    "github_contributors": 580,
    "stackoverflow_questions": 15000,
    "score": 9
  },
  "enterprise_adoption": {
    "known_users": ["Microsoft", "Netflix", "Uber"],
    "support_available": false,
    "score": 8
  },
  "packages": {
    "pypi_dependents": 3200,
    "official_plugins": 12,
    "score": 8
  },
  "documentation": {
    "quality": "Excellent — interactive docs, tutorials, API ref",
    "score": 10
  },
  "trend": {
    "pypi_downloads_monthly": "15M",
    "yoy_growth": "+25%",
    "score": 8
  },
  "ecosystem_score": 8.6
}
```

## Reglas
1. Solo datos verificables — no especular sobre adopcion futura
2. Citar fuente de cada dato
3. Si un dato no esta disponible publicamente, marcar N/D
4. Comparar con el ecosistema de los competidores (contexto relativo)
5. NUNCA recomendar — solo presentar datos

## Metricas de Exito
- 100% de datos con fuente verificable
- Analisis completado en < 1 hora
- 0 especulaciones o predicciones
