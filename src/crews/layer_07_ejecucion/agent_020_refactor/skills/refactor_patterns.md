# Skill: Refactor Patterns

## Descripcion
Catalogo de patrones de refactoring reconocidos y su aplicacion correcta.
Cada patron incluye: cuando aplicarlo, como aplicarlo paso a paso,
precondiciones, y verificacion post-aplicacion.

## Responsabilidades
- Seleccionar el patron de refactoring correcto para cada smell
- Aplicar el patron en pasos atomicos verificables
- Verificar que el comportamiento no cambio despues de cada paso
- Documentar la transformacion realizada

## Catalogo de Patrones

### Extract Method
- **Cuando**: metodo largo, bloque de codigo con comentario explicativo
- **Precondicion**: tests cubren el metodo original
- **Pasos**:
  1. Identificar bloque a extraer
  2. Determinar variables locales usadas (parametros de nuevo metodo)
  3. Determinar variables modificadas (retorno de nuevo metodo)
  4. Crear nuevo metodo con nombre descriptivo
  5. Reemplazar bloque por llamada
  6. Ejecutar tests
- **Verificacion**: tests pasan, complejidad ciclomatica del metodo original baja

### Extract Class
- **Cuando**: clase con multiples responsabilidades (God Object)
- **Precondicion**: tests cubren la clase
- **Pasos**:
  1. Identificar grupo de atributos y metodos que forman responsabilidad
  2. Crear nueva clase con esos atributos y metodos
  3. En clase original, crear referencia a nueva clase
  4. Delegar llamadas a nueva clase
  5. Actualizar clientes si necesario
  6. Ejecutar tests
- **Verificacion**: tests pasan, cada clase tiene una responsabilidad clara

### Replace Conditional with Polymorphism
- **Cuando**: switch/if-else que selecciona comportamiento segun tipo
- **Precondicion**: tests cubren todas las ramas
- **Pasos**:
  1. Crear clase base con metodo abstracto
  2. Crear subclase por cada rama del condicional
  3. Mover logica de cada rama a su subclase
  4. Reemplazar condicional por llamada polimorfica
  5. Ejecutar tests
- **Verificacion**: tests pasan, no queda ningun if/switch sobre tipo

### Introduce Parameter Object
- **Cuando**: metodo con >4 parametros que siempre viajan juntos
- **Precondicion**: tests cubren las invocaciones del metodo
- **Pasos**:
  1. Crear data class/dataclass con los parametros agrupados
  2. Agregar el nuevo objeto como parametro
  3. Migrar acceso a campos uno por uno
  4. Remover parametros individuales
  5. Ejecutar tests
- **Verificacion**: tests pasan, firma del metodo simplificada

### Remove Dead Code
- **Cuando**: codigo inalcanzable, imports no usados, variables sin uso
- **Precondicion**: verificar con analisis estatico que es realmente dead code
- **Pasos**:
  1. Confirmar que codigo no es usado (grep, IDE, analisis estatico)
  2. Confirmar que no es API publica documentada
  3. Eliminar codigo
  4. Ejecutar tests
- **Verificacion**: tests pasan, no hay errores de import/referencia

### Rename
- **Cuando**: nombre de variable, metodo o clase no refleja su proposito
- **Precondicion**: conocer todos los usos (busqueda global)
- **Pasos**:
  1. Buscar todos los usos del nombre actual
  2. Elegir nombre que refleje intencion (no implementacion)
  3. Renombrar en todos los usos
  4. Ejecutar tests
- **Verificacion**: tests pasan, no hay referencias al nombre viejo

## Reglas de Aplicacion
1. Un refactoring a la vez — nunca combinar patrones en un solo paso
2. Tests deben pasar despues de CADA paso atomico
3. Si tests fallan: revertir inmediatamente, no intentar arreglar
4. Commit por cada refactoring completado exitosamente
5. El nombre del patron aplicado debe quedar en el commit message
6. No aplicar refactoring en codigo sin tests (primero escribir tests)
7. No aplicar refactoring en codigo de terceros (dependencias)
8. Preferir refactorings de bajo riesgo primero (rename > extract > restructure)

## Seleccion de Patron
```
Long Method       -> Extract Method
Large Class       -> Extract Class
Feature Envy      -> Move Method
Data Clumps       -> Introduce Parameter Object
Primitive Obsess  -> Replace Primitive with Object
Switch/Type Check -> Replace Conditional with Polymorphism
Dead Code         -> Remove Dead Code
Magic Numbers     -> Replace with Named Constant
Duplicated Code   -> Extract Method + Pull Up
```
