# Skill: Use Case Mapping

## Descripcion
Mapeo de casos de uso completos con happy path, caminos alternativos,
y excepciones. Cada caso de uso documenta la interaccion completa
entre un actor y el sistema para lograr un objetivo.

## Formato de Caso de Uso
```markdown
# UC-NNN: [Nombre del caso de uso]

## Metadata
- Actor principal: [tipo de usuario]
- Modulo: [nombre]
- Historias relacionadas: US-NNN, US-NNN
- Precondiciones: [estado requerido antes de iniciar]
- Postcondiciones: [estado garantizado despues de completar]

## Happy Path (Flujo Principal)
1. [Actor] [accion]
2. [Sistema] [respuesta]
3. [Actor] [accion]
4. [Sistema] [respuesta]
...
N. [Sistema] [resultado final]

## Camino Alternativo A: [nombre]
En el paso [N] del Happy Path:
A.1. [Actor] [accion alternativa]
A.2. [Sistema] [respuesta]
A.3. Continuar en paso [M] del Happy Path

## Camino Alternativo B: [nombre]
[similar estructura]

## Excepcion E1: [nombre]
En el paso [N] del Happy Path:
E1.1. [Sistema] [detecta error/condicion excepcional]
E1.2. [Sistema] [muestra mensaje de error: "texto exacto"]
E1.3. [Sistema] [accion de recuperacion]
E1.4. Volver al paso [M] del Happy Path O terminar

## Reglas de Negocio Aplicables
- BR-NNN: [nombre]
- BR-NNN: [nombre]
```

## Ejemplo Completo
```markdown
# UC-005: Autenticacion con 2FA

## Metadata
- Actor principal: Usuario registrado
- Modulo: autenticacion
- Historias: US-042
- Precondiciones: Usuario tiene cuenta activa con 2FA habilitado
- Postcondiciones: Usuario autenticado con sesion activa

## Happy Path
1. Usuario navega a /login
2. Sistema muestra formulario de login (email, password)
3. Usuario ingresa email y password
4. Sistema valida credenciales contra base de datos
5. Sistema muestra campo para codigo 2FA
6. Usuario ingresa codigo de 6 digitos de su app autenticadora
7. Sistema valida codigo 2FA (TOTP, ventana de 30 segundos)
8. Sistema crea sesion JWT (1h expiracion)
9. Sistema redirige al dashboard

## Alternativa A: Login con "recordar dispositivo"
En el paso 5:
A.1. Sistema detecta cookie de dispositivo confiable (< 30 dias)
A.2. Sistema salta validacion 2FA
A.3. Continuar en paso 8

## Excepcion E1: Credenciales invalidas
En el paso 4:
E1.1. Sistema detecta email o password incorrectos
E1.2. Sistema muestra "Credenciales invalidas"
E1.3. Sistema incrementa contador de intentos fallidos
E1.4. Volver al paso 2

## Excepcion E2: Codigo 2FA incorrecto
En el paso 7:
E2.1. Sistema detecta codigo invalido o expirado
E2.2. Sistema muestra "Codigo invalido. Intenta de nuevo."
E2.3. Si intentos 2FA >= 5: bloquear cuenta 30 minutos
E2.4. Si intentos < 5: volver al paso 5
```

## Reglas
1. Todo caso de uso debe tener al menos 1 happy path
2. Minimo 1 camino alternativo (si aplica al dominio)
3. Minimo 1 excepcion (siempre hay algo que puede fallar)
4. Mensajes de error deben ser texto exacto (no generico)
5. Precondiciones y postcondiciones obligatorias

## Metricas de Exito
- 100% de funcionalidades cubiertas por al menos 1 caso de uso
- Cada caso de uso tiene happy path + alternativa + excepcion
- 0 mensajes de error genericos ("Ha ocurrido un error")
