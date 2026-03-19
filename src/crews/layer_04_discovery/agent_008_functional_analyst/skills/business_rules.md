# Skill: Business Rules Documentation

## Descripcion
Documentacion de reglas de negocio en formato SI/ENTONCES/SINO.
Cada regla es explicita, completa (caso positivo y negativo), y
trazable a la sesion de relevamiento y historias de usuario.

## Formato Estandar
```markdown
# BR-NNN: [Nombre descriptivo]

## Regla
SI [condicion precisa y medible]
ENTONCES [accion o resultado cuando se cumple la condicion]
SINO [accion o resultado cuando NO se cumple]

## Excepciones
- SI [condicion excepcional 1] ENTONCES [manejo especial]
- SI [condicion excepcional 2] ENTONCES [manejo especial]

## Metadata
- Modulo: [nombre]
- Sesion: SES-YYYY-MM-DD-NNN
- Historias: US-NNN, US-NNN
- Dominio: [autenticacion | validacion | calculo | autorizacion | workflow]

## Notas
[Aclaraciones del cliente o contexto adicional]
```

## Tipos de Reglas de Negocio

### 1. Reglas de Validacion
Verifican que datos cumplen condiciones antes de procesarlos.
```
BR-012: Validacion de email
SI el campo email contiene un formato valido (RFC 5322)
ENTONCES aceptar el dato y continuar el proceso
SINO mostrar error "Formato de email invalido" y no procesar

Excepciones:
- SI el email tiene dominio .test ENTONCES rechazar siempre
  (emails de prueba no permitidos en produccion)
```

### 2. Reglas de Calculo
Definen formulas o algoritmos de negocio.
```
BR-020: Calculo de descuento por volumen
SI la cantidad solicitada >= 100 unidades
ENTONCES aplicar descuento del 15% sobre precio base
SINO SI la cantidad >= 50
ENTONCES aplicar descuento del 8%
SINO aplicar precio base sin descuento

Excepciones:
- SI el producto esta en promocion ENTONCES no acumular descuentos
```

### 3. Reglas de Autorizacion
Definen quien puede hacer que.
```
BR-030: Autorizacion de reembolso
SI el usuario tiene rol "supervisor" O "admin"
ENTONCES permitir procesar reembolso hasta $10,000
SINO rechazar con mensaje "No tiene permisos para esta operacion"

Excepciones:
- SI el reembolso > $10,000 ENTONCES requiere aprobacion de "admin"
  independiente del rol del solicitante
```

### 4. Reglas de Workflow
Definen transiciones de estado.
```
BR-040: Transicion de estado de pedido
SI el pedido esta en estado "pendiente_pago" Y el pago fue confirmado
ENTONCES cambiar estado a "en_preparacion" Y notificar al area de logistica
SINO mantener en "pendiente_pago" Y enviar recordatorio cada 24h

Excepciones:
- SI pasaron mas de 72h sin pago ENTONCES cancelar automaticamente
```

## Checklist de Calidad
Para cada regla verificar:
- [ ] La condicion es precisa y medible (no ambigua)
- [ ] El caso ENTONCES esta completo (que pasa cuando SI)
- [ ] El caso SINO esta completo (que pasa cuando NO)
- [ ] Las excepciones estan documentadas
- [ ] La regla es trazable a sesion e historia
- [ ] No contradice otra regla existente (verificar con Gap Detection)

## Reglas
1. Toda regla debe tener caso SI y caso SINO — nunca dejar el negativo implicito
2. Condiciones deben ser medibles — no usar "muchos", "pocos", "adecuado"
3. Cada regla referencia su fuente (sesion de relevamiento)
4. Reglas que se contradicen se escalan al PO para decision
5. Agrupar reglas por dominio funcional para facilitar revision

## Metricas de Exito
- 100% de reglas con caso SINO documentado
- 0 reglas con condiciones ambiguas
- 100% trazables a sesion de relevamiento
- 0 contradicciones entre reglas (verificadas por Gap Detection)
