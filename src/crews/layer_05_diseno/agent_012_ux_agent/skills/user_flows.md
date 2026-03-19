# Skill: User Flows

## Descripcion
Creacion de diagramas de flujo de usuario en Mermaid que documentan cada
camino posible que un usuario puede tomar al interactuar con el sistema.
Cada flujo se deriva de un Use Case y cubre happy path, caminos alternativos
y manejo de errores.

## Responsabilidades
- Traducir Use Cases en diagramas de flujo visuales
- Identificar todos los caminos posibles (happy, alternativo, error)
- Asegurar que ningun flujo termine sin resolucion
- Vincular cada paso con la pantalla/wireframe correspondiente
- Documentar decisiones de UX en cada bifurcacion

## Nomenclatura
- User Flow: UF-NNN (secuencial)
- Vinculado a: UC-NNN (Use Case de origen)
- Referencia a: WF-NNN (wireframes de destino)

## Estructura de un User Flow

### Elementos del Diagrama Mermaid
```mermaid
flowchart TD
    START([Inicio: Usuario en pagina de login]) --> INPUT[Ingresa credenciales]
    INPUT --> VALIDATE{Credenciales validas?}
    VALIDATE -->|Si| REDIRECT[Redirigir a dashboard]
    VALIDATE -->|No| ERROR[Mostrar error]
    ERROR --> RETRY{Intentos < 3?}
    RETRY -->|Si| INPUT
    RETRY -->|No| LOCK[Bloquear cuenta 15min]
    LOCK --> END_LOCK([Fin: Cuenta bloqueada])
    REDIRECT --> END_OK([Fin: Usuario autenticado])
```

### Anotaciones Obligatorias por Nodo
- **Accion**: que hace el usuario o el sistema
- **Pantalla**: WF-NNN donde ocurre
- **Datos**: que datos se necesitan o se muestran
- **Feedback**: que ve el usuario como resultado

## Reglas de Calidad
1. Todo flujo tiene exactamente un START y al menos un END
2. Cada decision (diamante) tiene al menos 2 salidas
3. No hay nodos huerfanos (sin conexion entrante o saliente)
4. Todo camino de error ofrece una salida al usuario (retry, contactar soporte, volver)
5. Longitud maxima de happy path: 10 pasos (si es mayor, dividir en sub-flujos)
6. Cada paso tiene feedback visual para el usuario
7. Los loops deben tener condicion de salida (maximo reintentos, timeout)

## Proceso de Creacion
```
1. Leer UC-NNN completo del Functional Analyst
2. Extraer flujo principal (happy path)
3. Identificar decision points
4. Para cada decision, trazar caminos alternativos
5. Agregar manejo de errores en cada paso que puede fallar
6. Validar: todos los caminos terminan?
7. Anotar pantalla WF-NNN para cada paso visual
8. Generar Mermaid con MermaidGeneratorTool
9. Validar sintaxis del Mermaid
10. Almacenar en artifacts/ux/flows/UF-NNN.md
```

## Ejemplo Completo
Dado UC-003 "Autenticacion con Google OAuth":
```mermaid
flowchart TD
    S([Inicio: WF-001 Login]) --> CLICK[Click 'Iniciar con Google']
    CLICK --> POPUP[Abrir popup OAuth de Google - WF-002]
    POPUP --> SELECT[Seleccionar cuenta Google]
    SELECT --> AUTH{Google autoriza?}
    AUTH -->|Si| CALLBACK[Callback con token]
    AUTH -->|No| DENIED[Mostrar 'Acceso denegado' - WF-001]
    DENIED --> S
    CALLBACK --> EXIST{Usuario existe?}
    EXIST -->|Si| LOGIN[Redirigir a Dashboard - WF-010]
    EXIST -->|No| REGISTER[Crear cuenta + Redirigir - WF-003]
    LOGIN --> E1([Fin: Autenticado])
    REGISTER --> E2([Fin: Registrado y autenticado])
```
