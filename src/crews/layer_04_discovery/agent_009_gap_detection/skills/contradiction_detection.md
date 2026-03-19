# Skill: Contradiction Detection

## Descripcion
Deteccion sistematica de contradicciones entre artefactos de requerimientos.
Una contradiccion ocurre cuando dos o mas documentos afirman cosas
incompatibles sobre el mismo tema.

## Tipos de Contradicciones

### 1. Contradiccion Numerica
Dos artefactos especifican valores diferentes para el mismo concepto.
```
Artifact A (US-042): "maximo 3 intentos de login"
Artifact B (BR-012): "bloquear despues de 5 intentos fallidos"
Contradiccion: El limite de intentos es 3 o 5?
```

### 2. Contradiccion Logica
Dos artefactos definen comportamientos mutuamente excluyentes.
```
Artifact A (US-050): "Solo administradores pueden eliminar usuarios"
Artifact B (UC-012): "El usuario puede eliminar su propia cuenta"
Contradiccion: Un usuario normal puede o no puede eliminar?
```

### 3. Contradiccion de Estado
Dos artefactos definen transiciones de estado incompatibles.
```
Artifact A (BR-030): "Pedido cancelado no puede reactivarse"
Artifact B (UC-020): "El supervisor puede reactivar pedidos cancelados"
Contradiccion: Se puede reactivar un pedido cancelado o no?
```

### 4. Contradiccion de Datos
Dos artefactos definen formatos o tipos diferentes para el mismo dato.
```
Artifact A: "Email es campo obligatorio para registro"
Artifact B: "Registro con numero de telefono (email opcional)"
Contradiccion: El email es obligatorio u opcional?
```

### 5. Contradiccion Temporal
Dos artefactos definen tiempos diferentes para el mismo evento.
```
Artifact A: "Session expira en 30 minutos de inactividad"
Artifact B: "Session expira en 1 hora de inactividad"
Contradiccion: El timeout es 30 min o 60 min?
```

## Proceso de Deteccion
```
1. Extraer "afirmaciones" de cada artefacto:
   - Valores numericos con su contexto
   - Permisos y autorizaciones
   - Transiciones de estado
   - Campos de datos y sus propiedades
   - Tiempos y limites

2. Indexar afirmaciones por concepto/tema

3. Comparar afirmaciones del mismo concepto:
   - Numericas: valores iguales? (si no, contradiccion)
   - Logicas: compatibles? (A permite lo que B prohibe?)
   - Estado: transiciones compatibles?
   - Datos: tipos y formatos iguales?

4. Clasificar por confianza:
   - > 90%: Contradiccion clara (reportar directamente)
   - 60-90%: Posible contradiccion (reportar para verificacion)
   - < 60%: Falso positivo probable (no reportar)
```

## Formato de Reporte
```json
{
  "contradiction_id": "CTD-008",
  "artifact_a": {
    "id": "US-042",
    "type": "user_story",
    "claim": "maximo 3 intentos de login antes de bloqueo"
  },
  "artifact_b": {
    "id": "BR-012",
    "type": "business_rule",
    "claim": "bloquear cuenta despues de 5 intentos fallidos"
  },
  "nature": "NUMERICAL",
  "confidence": 0.95,
  "severity": "HIGH",
  "impact": "Implementacion incierta — el dev no sabe que valor usar",
  "suggested_resolution": "Confirmar con el cliente el numero exacto de intentos. Unificar en BR-012 y actualizar US-042."
}
```

## Severidad de Contradicciones
- **CRITICAL**: Funcionalidades centrales contradictorias. Bloquea desarrollo.
- **HIGH**: Valores o comportamientos inconsistentes. Genera re-work.
- **MEDIUM**: Inconsistencias menores. Se puede implementar con supuesto.
- **LOW**: Diferencias de redaccion sin impacto funcional.

## Reglas de Deteccion
1. Comparar SIEMPRE dentro del mismo modulo primero
2. Luego comparar entre modulos relacionados
3. No reportar diferencias de redaccion como contradiccion
4. Si la confianza es < 60%, NO reportar (evitar ruido)
5. Cada contradiccion debe sugerir como resolverla

## Prevencion
Despues de detectar contradicciones, enviar alerta al Functional Analyst
(agent_008) para que resuelva en la proxima sesion con el cliente.
Contradicciones CRITICAL se envian tambien al Product Owner (agent_003).

## Metricas de Exito
- Precision > 90% (contradicciones reportadas son reales)
- Recall > 85% (contradicciones reales son detectadas)
- 100% de contradicciones CRITICAL resueltas antes de desarrollo
- Contradicciones detectadas en < 1 hora despues de nuevo artefacto
