# Skill: Code Standards

## Descripcion
Estandares de calidad de codigo que el Code Generator debe cumplir en
toda implementacion. Define convenciones de naming, estructura de archivos,
patrones de diseno, y practicas de codigo limpio.

## Responsabilidades
- Seguir convenciones de naming consistentes
- Aplicar patrones de diseno del proyecto
- Escribir codigo legible y mantenible
- Documentar inline donde la logica no es obvia
- Adherirse a los linters configurados

## Convenciones de Naming

### Variables y Funciones
```typescript
// camelCase para variables y funciones
const userName = "john";
function getUserById(id: string): User { }

// PascalCase para clases, interfaces y types
class UserService { }
interface IUserRepository { }
type UserResponse = { }

// UPPER_SNAKE_CASE para constantes
const MAX_RETRIES = 3;
const API_BASE_URL = process.env.API_URL;

// Prefijos semanticos
const isActive = true;        // boolean: is, has, can, should
const hasPermission = false;
function fetchUsers(): void { } // async operations: fetch, load, send
function calculateTotal(): number { } // computations: calculate, compute, get
function validateEmail(): boolean { } // validations: validate, check, verify
```

### Archivos y Directorios
```
kebab-case para archivos: user-service.ts, create-user.dto.ts
PascalCase para componentes React: UserProfile.tsx, LoginForm.tsx
.spec.ts o .test.ts para tests
.types.ts para type definitions
.constants.ts para constantes
```

## Estructura de un Servicio
```typescript
// Imports agrupados: 1) externos, 2) internos, 3) tipos
import { Injectable } from '@nestjs/common';
import { UserRepository } from '../repositories/user.repository';
import { CreateUserDto, UserResponseDto } from '../dto';

@Injectable()
export class UserService {
  constructor(
    private readonly userRepository: UserRepository,
  ) {}

  // Metodos publicos primero, privados despues
  async createUser(dto: CreateUserDto): Promise<UserResponseDto> {
    // Validar input
    this.validateCreateUser(dto);

    // Ejecutar logica de negocio
    const user = await this.userRepository.create(dto);

    // Retornar DTO (nunca exponer el modelo directamente)
    return this.toResponseDto(user);
  }

  private validateCreateUser(dto: CreateUserDto): void {
    // Validaciones de negocio (BR-NNN)
  }

  private toResponseDto(user: User): UserResponseDto {
    // Mapping modelo → DTO
  }
}
```

## Patrones Obligatorios
1. **Repository Pattern**: acceso a datos siempre via repositorio
2. **DTO Pattern**: nunca exponer modelos de DB directamente
3. **Dependency Injection**: usar constructor injection
4. **Error Handling**: try-catch en controllers, custom exceptions en servicios
5. **Validation**: validar inputs en el borde (controller/DTO)
6. **Immutability**: preferir const, evitar mutaciones innecesarias

## Reglas de Codigo Limpio
1. Funciones: maximo 30 lineas (si es mayor, extraer)
2. Parametros: maximo 3 (si son mas, usar objeto)
3. Archivos: maximo 300 lineas (si es mayor, dividir)
4. Nesting: maximo 3 niveles de indentacion (usar early return)
5. Comentarios: solo para el "por que", nunca para el "que"
6. Magic numbers: extraer a constantes con nombre descriptivo
7. DRY: si algo se repite 3+ veces, extraer a funcion/componente

## Anti-Patrones Prohibidos
- God classes (clases que hacen todo)
- Callback hell (usar async/await)
- Mutacion de parametros de entrada
- Excepciones silenciadas (catch vacio)
- Strings magicas para estados (usar enums)
- Import circular
