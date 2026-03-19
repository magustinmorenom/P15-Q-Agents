# Skill: Acceptance Criteria Writing

## Descripcion
Redaccion de criterios de aceptacion en formato Given-When-Then (Gherkin)
para cada historia de usuario. Los criterios definen exactamente que debe
cumplirse para considerar la historia como completada.

## Formato Given-When-Then
```gherkin
AC-001: [Titulo descriptivo del criterio]
Given [contexto inicial / precondiciones]
When [accion que ejecuta el usuario o el sistema]
Then [resultado esperado observable]
```

## Cobertura Requerida por Historia
Cada historia debe tener entre 3 y 8 criterios que cubran:
1. **Happy Path** (obligatorio): Flujo principal de exito
2. **Alternativa 1** (obligatorio): Otro camino valido al exito
3. **Alternativa 2** (obligatorio): Tercer camino si aplica
4. **Error/Excepcion** (obligatorio): Que pasa cuando algo falla
5. **Validacion de Datos** (si aplica): Inputs validos e invalidos
6. **Edge Case** (si aplica): Limites, valores nulos, concurrencia
7. **Performance** (si aplica): Tiempos de respuesta esperados
8. **Seguridad** (si aplica): Autorizacion, sanitizacion, etc.

## Reglas de Calidad
1. **Especifico**: No usar palabras ambiguas ("rapido", "adecuado", "correcto")
   - MAL: "Then el sistema responde rapido"
   - BIEN: "Then el sistema responde en menos de 200ms"

2. **Testeable**: Cada criterio debe poder verificarse automaticamente
   - MAL: "Then el usuario esta satisfecho"
   - BIEN: "Then el sistema muestra el mensaje 'Operacion exitosa'"

3. **Independiente**: Un criterio no depende de otro para ser validado
   - MAL: "Given el resultado del AC-001..."
   - BIEN: "Given un usuario autenticado con rol admin..."

4. **Trazable**: Cada criterio referencia su historia de origen
   - Formato: US-XXX/AC-NNN

## Ejemplo Completo
```gherkin
# US-042: Login con autenticacion de dos factores

AC-001: Login exitoso con 2FA valido
Given un usuario registrado con 2FA habilitado
  And el usuario tiene la app de autenticacion configurada
When el usuario ingresa email y password correctos
  And ingresa el codigo 2FA valido de 6 digitos
Then el sistema autentica al usuario
  And redirige al dashboard principal
  And registra el login en el log de auditoria

AC-002: Login con codigo 2FA expirado
Given un usuario registrado con 2FA habilitado
When el usuario ingresa credenciales correctas
  And ingresa un codigo 2FA que expiro hace mas de 30 segundos
Then el sistema muestra "Codigo expirado. Genera uno nuevo."
  And no autentica al usuario
  And incrementa el contador de intentos fallidos

AC-003: Bloqueo por multiples intentos fallidos
Given un usuario con 2FA habilitado
  And el usuario ya fallo 4 intentos de 2FA en los ultimos 15 minutos
When el usuario ingresa un quinto codigo 2FA incorrecto
Then el sistema bloquea la cuenta por 30 minutos
  And envia email de notificacion de bloqueo al usuario
  And registra el evento de seguridad
```

## Metricas de Exito
- 100% de historias priorizadas tienen ACs antes de pasar a desarrollo
- 0 criterios ambiguos (revisados por Gap Detection)
- Cobertura minima: happy path + 1 alternativa + 1 error por historia
