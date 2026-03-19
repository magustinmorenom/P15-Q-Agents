# Skill: Prompt Improvement

## Descripcion
Mejora sistematica de prompts de agentes (backstories, task descriptions,
skill instructions) basada en datos de performance. Cada mejora propuesta
esta respaldada por evidencia cuantitativa de problemas observados.

## Responsabilidades
- Analizar relacion entre formulacion de prompts y errores de agentes
- Identificar ambiguedades, contradicciones o gaps en prompts actuales
- Proponer mejoras especificas con diff exacto
- Estimar impacto de cada mejora
- Verificar efectividad de mejoras implementadas

## Framework de Analisis de Prompts

### 1. Claridad
El prompt es claro y no ambiguo?
- Instrucciones contradictorias
- Terminos no definidos
- Scope no delimitado
- Prioridades no claras entre instrucciones conflictivas

### 2. Completitud
El prompt cubre todos los escenarios?
- Edge cases no mencionados
- Escenarios de error no cubiertos
- Pasos faltantes en el workflow
- Outputs esperados no definidos

### 3. Especificidad
El prompt es lo suficientemente especifico?
- Criterios de calidad no cuantificados
- "Bueno" sin definir que es bueno
- Instrucciones genericas sin ejemplos
- Reglas sin umbrales (ej: "rapido" sin definir ms)

### 4. Contexto
El prompt tiene el contexto necesario?
- Falta de referencia a constraints del sistema
- No menciona herramientas disponibles
- No menciona interaccion con otros agentes
- Falta de ejemplos de input/output esperado

## Input
```yaml
prompt_improvement_request:
  agent_id: "agent_006"
  prompt_type: "backstory" | "task_description" | "skill"
  file_path: "src/crews/layer_07_ejecucion/agent_006_backend/config/agents.yaml"
  error_patterns: ["PAT-023", "PAT-041"]
```

## Output
```json
{
  "prompt_improvements": [
    {
      "id": "PIMP-042",
      "agent": "agent_006_backend",
      "file": "config/agents.yaml",
      "type": "backstory",
      "problem": "Backstory no menciona patrones async/await, causando 40% failure rate en handlers async",
      "evidence": {
        "pattern_ref": "PAT-023",
        "error_rate": "40%",
        "occurrences_last_sprint": 12
      },
      "current_text": "...generando codigo backend limpio y funcional...",
      "proposed_text": "...generando codigo backend limpio y funcional. Para handlers asincronos, siempre usas async/await con proper error handling y timeout management. Cada endpoint async tiene su correspondiente test con mock de I/O...",
      "expected_impact": "Reducir error rate de async handlers de 40% a <10%",
      "verification": "Medir error rate de agent_006 en tareas async en proximo sprint",
      "priority": "high"
    }
  ]
}
```

## Reglas
1. Toda propuesta debe tener evidencia cuantitativa (no "creo que...")
2. Proporcionar diff exacto: texto actual vs texto propuesto
3. No cambiar la personalidad del agente — solo agregar claridad/completitud
4. Mantener el tono y estilo del backstory original (voseo argentino)
5. No hacer el prompt mas largo de lo necesario — cada palabra debe sumar
6. Verificar que la mejora no contradiga otras instrucciones del mismo prompt
7. Estimar impacto como reduccion porcentual del error observado
8. Proponer UN cambio a la vez (no reescribir todo el prompt)
9. Mejoras high priority: errores >3 veces/sprint con impacto >4 horas
10. Despues de implementar una mejora, verificar en el sprint siguiente

## Anti-Patterns de Prompts a Evitar
- Instrucciones contradictorias ("se flexible pero estricto")
- Listas demasiado largas (>10 items pierde efectividad)
- Negaciones multiples ("no dejes de no verificar...")
- Abstracciones sin ejemplos ("produce codigo de alta calidad")
- Roles conflictivos ("sos developer Y tester Y reviewer")

## Ejemplo de Uso
```
1. Obtener patron de error via context_manager
2. Leer prompt actual del agente afectado con file_read
3. Analizar relacion entre prompt y errores
4. Identificar gap o ambiguedad
5. Formular propuesta de cambio
6. Estimar impacto
7. Documentar propuesta
8. Publicar via message_bus para review
```
