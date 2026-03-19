# Skill: Benchmark Research

## Descripcion
Investigacion de benchmarks confiables para tecnologias en evaluacion.
Busca, verifica, y documenta resultados de performance de fuentes
acreditadas. Declara explicitamente cuando no hay datos confiables.

## Fuentes de Benchmarks Confiables

### Tier 1: Gold Standard
- **TechEmpower Framework Benchmarks**: Web frameworks, DB drivers
  - URL: techempower.com/benchmarks
  - Confiabilidad: ALTA — hardware controlado, metodologia publica
- **DB-Engines**: Rankings y comparaciones de bases de datos
  - URL: db-engines.com
  - Confiabilidad: ALTA — datos agregados de multiples fuentes
- **Publicaciones academicas**: Papers con peer review
  - Confiabilidad: ALTA — metodologia rigurosa

### Tier 2: Good Reference
- **Blogs de empresas tech**: Netflix, Uber, Cloudflare, Discord
  - Confiabilidad: MEDIA-ALTA — datos reales pero contexto especifico
- **Repositorios de benchmarks en GitHub**: Comunidad open source
  - Confiabilidad: MEDIA — verificar metodologia y fecha
- **Documentacion oficial**: Benchmarks publicados por el vendor
  - Confiabilidad: MEDIA — posible sesgo hacia el producto

### Tier 3: Use with Caution
- **Blog posts individuales**: Autores independientes
  - Confiabilidad: BAJA-MEDIA — verificar reproducibilidad
- **Social media**: Reddit, Twitter, HN discussions
  - Confiabilidad: BAJA — anecdotico, no reproducible

## Protocolo de Investigacion
```
1. Definir las metricas de benchmark relevantes:
   - Throughput (requests/sec, operations/sec)
   - Latencia (p50, p95, p99)
   - Memoria (peak, average)
   - Startup time
   - Concurrencia (max concurrent connections/operations)

2. Buscar benchmarks en orden de confiabilidad (Tier 1 -> 2 -> 3)

3. Para cada benchmark encontrado, verificar:
   - Fecha: < 12 meses (benchmarks viejos pueden no ser relevantes)
   - Version: Misma major version que evaluamos
   - Hardware: Documentado y comparable
   - Configuracion: Default o tuned (documentar cual)
   - Reproducibilidad: Se pueden reproducir los resultados?

4. Si no hay benchmark confiable:
   DECLARAR: "No se encontro benchmark confiable para [metrica].
   Se recomienda realizar benchmark propio con [sugerencia de setup]."
```

## Formato de Reporte
```markdown
## Benchmark: [Tecnologia A vs B] — Performance

### Fuente: TechEmpower Round 22 (2025-11-15)
- Hardware: AMD EPYC 7742, 256GB RAM, Ubuntu 22.04
- Config: Default settings

| Metrica          | Tecnologia A | Tecnologia B | Unidad    |
|------------------|:------------:|:------------:|-----------|
| JSON serializa.  | 850,000      | 720,000      | req/sec   |
| DB single query  | 145,000      | 132,000      | req/sec   |
| DB multi query   | 12,500       | 11,800       | req/sec   |
| Plaintext        | 1,200,000    | 980,000      | req/sec   |

### Datos No Disponibles
- Latencia p99: N/D — TechEmpower no reporta percentiles de latencia
- Memory usage: N/D — Se recomienda benchmark propio en entorno target
```

## Reglas
1. NUNCA inventar datos de benchmark — mejor declarar N/D
2. Siempre citar fuente con URL y fecha
3. No usar benchmarks de mas de 12 meses sin disclaimer
4. Verificar que la version benchmarkeada es la que evaluamos
5. Si el benchmark es del vendor, notar el posible sesgo
6. NUNCA recomendar basado en benchmarks — solo presentar datos

## Metricas de Exito
- 100% de benchmarks con fuente y fecha
- 0 datos inventados o extrapolados sin disclaimer
- N/D declarado explicitamente cuando no hay datos
- Reporte completado en < 1 hora
