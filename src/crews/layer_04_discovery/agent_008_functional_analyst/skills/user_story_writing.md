# Skill: User Story Writing

## Descripcion
Redaccion de historias de usuario en formato estandar cumpliendo los
criterios INVEST. Cada historia es autocontenida, valuable, y estimable.

## Formato de Historia
```markdown
# US-NNN: [Titulo descriptivo]

## Historia
Como [tipo de usuario],
Quiero [funcionalidad/accion],
Para [beneficio/valor de negocio].

## Metadata
- Modulo: [nombre_modulo]
- Sesion de origen: SES-YYYY-MM-DD-NNN
- Prioridad: [Pendiente scoring WSJF]
- Tamano estimado: [XS | S | M | L | XL]
- Dependencias: [US-NNN, US-NNN] o "Ninguna"

## Notas de Contexto
[Informacion adicional del relevamiento relevante para esta historia]

## Preguntas Abiertas
- [Pregunta pendiente 1]
- [Pregunta pendiente 2]
```

## Checklist INVEST
Verificar cada historia contra estos criterios:

### I - Independent
- La historia puede implementarse sin necesidad de otra historia?
- Si depende de otra, puede hacerse con un mock/stub?
- Si no es independiente, considerar fusionar o reordenar

### N - Negotiable
- El "que" es claro pero el "como" es flexible?
- No especifica implementacion tecnica?
- El equipo de ejecucion puede elegir el approach?

### V - Valuable
- Entrega valor visible al usuario O al negocio?
- El PO puede explicar por que esto importa?
- Si se completa esta historia sola, el usuario nota algo?

### E - Estimable
- El equipo puede estimar el esfuerzo?
- Si no, falta informacion — generar pregunta al cliente
- Si es demasiado grande para estimar, descomponer

### S - Small
- Puede completarse en un sprint (2 semanas)?
- Si no, descomponer en historias mas chicas
- Guia de tamanos:
  - XS: < 2 horas de agentes
  - S: 2-8 horas
  - M: 1-2 dias
  - L: 2-5 dias
  - XL: > 5 dias (DEBE descomponerse)

### T - Testable
- Se puede escribir al menos 1 test automatizado para esta historia?
- Los criterios de aceptacion son verificables?
- Si no es testable, reescribir hasta que lo sea

## Ejemplo Completo
```markdown
# US-042: Login con autenticacion de dos factores

## Historia
Como usuario registrado,
Quiero autenticarme con email, password, y codigo 2FA,
Para acceder de forma segura a mi cuenta.

## Metadata
- Modulo: autenticacion
- Sesion de origen: SES-2026-03-10-001
- Prioridad: Pendiente WSJF
- Tamano estimado: M
- Dependencias: US-040 (Registro de usuario)

## Notas de Contexto
El cliente requiere 2FA obligatorio para todos los usuarios.
Se acepta TOTP (Google Authenticator, Authy) como metodo.
SMS no es aceptable por razones de costo.

## Preguntas Abiertas
- Cuantos intentos fallidos de 2FA antes de bloquear?
```

## Reglas
1. Una historia por funcionalidad — no historias "paraguas"
2. Formato "Como... Quiero... Para..." obligatorio
3. Cada historia referencia su sesion de origen
4. Si una historia es XL, descomponer ANTES de entregar al PO
5. Preguntas abiertas se resuelven ANTES de pasar a desarrollo

## Metricas de Exito
- 100% de historias cumplen INVEST
- 0 historias tamano XL sin descomponer
- 100% de historias trazables a sesion de relevamiento
