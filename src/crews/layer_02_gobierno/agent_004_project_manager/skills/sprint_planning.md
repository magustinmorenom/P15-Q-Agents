# Skill: Sprint Planning

## Descripcion
Planificacion de sprints basada en datos: velocity historica, capacidad
de agentes, backlog priorizado, y dependencias. Cada sprint se planifica
con 80% de capacidad para dejar buffer ante imprevistos.

## Proceso de Planificacion
```
1. Obtener velocity de ultimos 3 sprints (metrics_calculator)
2. Calcular capacidad disponible:
   - Contar agentes activos por layer
   - Restar agentes en mantenimiento/pausa
   - Aplicar factor 0.8 (20% buffer)
3. Definir puntos planificables = avg_velocity * 0.8
4. Seleccionar historias del backlog (orden WSJF)
   - Sumar puntos hasta llenar capacidad
   - Verificar que no hay hard deps sin resolver
5. Definir Sprint Goal (1 frase, objetivo unico)
6. Publicar plan
```

## Calculo de Capacidad
```
capacidad_bruta = sum(agentes_activos_por_layer * factor_productividad_layer)
capacidad_neta = capacidad_bruta * 0.80  # 20% buffer
puntos_planificables = min(capacidad_neta, avg_velocity_3_sprints)
```

Factores de productividad por layer:
- Layer 07 (Ejecucion): 1.0 (referencia)
- Layer 04 (Discovery): 0.8 (mas iteraciones por punto)
- Layer 09 (Control): 0.7 (revisiones requieren mas ciclos)
- Layer 10 (Entrega): 0.9 (mayormente automatizado)

## Sprint Goal
El sprint goal debe ser:
- **Unico**: Un solo objetivo principal (no una lista)
- **Medible**: Se puede verificar si se cumplio o no
- **Alineado**: Conectado con el roadmap del PO
- Ejemplo: "Completar modulo de autenticacion con 2FA end-to-end"

## Reglas
1. Nunca planificar al 100% de capacidad — siempre 80% maximo
2. Si la velocity tiene tendencia descendente, planificar aun mas conservador
3. No incluir historias con hard deps fuera del sprint sin plan de mitigacion
4. Sprint duration fija: 2 semanas (10 dias habiles)
5. Si una historia es mas grande que 40% de la capacidad, descomponer

## Output
```json
{
  "sprint_id": "SPR-005",
  "sprint_goal": "Completar modulo de autenticacion con 2FA end-to-end",
  "start_date": "2026-03-10",
  "end_date": "2026-03-24",
  "capacity": {
    "agents_available": 18,
    "buffer_pct": 20,
    "planned_points": 34
  },
  "velocity_ref": {
    "spr_002": 38,
    "spr_003": 42,
    "spr_004": 40,
    "average": 40,
    "planned_pct": 85
  },
  "stories": [
    {"id": "US-042", "title": "Login con 2FA", "points": 8},
    {"id": "US-043", "title": "Registro con verificacion", "points": 5}
  ]
}
```

## Metricas de Exito
- Sprint goal completado > 80% de los sprints
- Variacion entre planificado y completado < 15%
- Buffer utilizado < 80% (si siempre se usa todo, el buffer es muy chico)
