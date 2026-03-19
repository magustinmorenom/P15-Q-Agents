# Skill: Backend Implementation

## Descripcion
Implementacion de la capa backend de una historia de usuario. Incluye
modelos de datos, repositorios, servicios de negocio, controllers de API,
migraciones, y validaciones. Sigue estrictamente los contratos del
Solution Architect y las business rules del Functional Analyst.

## Responsabilidades
- Implementar modelos de datos segun schema del SA
- Crear repositorios con el patron definido
- Implementar logica de negocio en servicios
- Exponer endpoints segun contratos de API
- Agregar validaciones de business rules
- Crear migraciones de base de datos

## Arquitectura Backend (por modulo)
```
src/modules/{module}/
├── models/
│   └── user.model.ts          # Entidad/modelo de datos
├── repositories/
│   └── user.repository.ts     # Acceso a datos (DB)
├── services/
│   └── user.service.ts        # Logica de negocio
├── controllers/
│   └── user.controller.ts     # Endpoints de API
├── dto/
│   ├── create-user.dto.ts     # Input validation
│   └── user-response.dto.ts   # Output formatting
├── validators/
│   └── user.validators.ts     # Custom validators (BRs)
└── types/
    └── user.types.ts           # Interfaces del contrato
```

## Flujo de una Request
```
Request → Controller → Validation (DTO) → Service → Repository → DB
                                              ↓
Response ← Controller ← DTO mapping ← Service result
```

## Implementacion por Capa

### 1. Modelo de Datos
```typescript
// Desde el schema del Solution Architect
@Entity('users')
export class User {
  @PrimaryGeneratedColumn('uuid')
  id: string;

  @Column({ unique: true })
  email: string;

  @Column()
  name: string;

  @Column({ type: 'enum', enum: UserStatus, default: UserStatus.ACTIVE })
  status: UserStatus;

  @CreateDateColumn()
  createdAt: Date;
}
```

### 2. Repositorio
```typescript
// Implementa la interfaz del contrato del SA
@Injectable()
export class UserRepository implements IUserRepository {
  constructor(
    @InjectRepository(User)
    private readonly repo: Repository<User>,
  ) {}

  async findById(id: string): Promise<User | null> {
    return this.repo.findOne({ where: { id } });
  }

  async create(data: CreateUserData): Promise<User> {
    const user = this.repo.create(data);
    return this.repo.save(user);
  }
}
```

### 3. Servicio (Logica de Negocio)
```typescript
@Injectable()
export class UserService {
  constructor(
    private readonly userRepo: UserRepository,
  ) {}

  async createUser(dto: CreateUserDto): Promise<UserResponseDto> {
    // BR-015: Email debe ser unico
    const existing = await this.userRepo.findByEmail(dto.email);
    if (existing) {
      throw new ConflictException('Email already registered'); // BR-015
    }

    // BR-016: Password debe cumplir politica
    this.validatePasswordPolicy(dto.password); // BR-016

    const user = await this.userRepo.create(dto);
    return UserResponseDto.fromEntity(user);
  }
}
```

### 4. Controller
```typescript
@Controller('users')
export class UserController {
  constructor(private readonly userService: UserService) {}

  @Post()
  @HttpCode(201)
  async createUser(@Body() dto: CreateUserDto): Promise<UserResponseDto> {
    return this.userService.createUser(dto);
  }
}
```

## Validaciones
- DTOs: validacion de formato (email valido, string no vacio, etc.)
- Servicios: validacion de negocio (BRs: unicidad, permisos, limites)
- Repositorios: solo acceso a datos, sin logica

## Manejo de Errores
```typescript
// Custom exceptions mapeadas a HTTP status
throw new NotFoundException('User not found');      // 404
throw new ConflictException('Email exists');         // 409
throw new ForbiddenException('No permission');       // 403
throw new BadRequestException('Invalid data');       // 400
throw new InternalServerException('Unexpected');     // 500
```

## Reglas
1. Business logic SOLO en servicios (no en controllers ni repos)
2. Controllers: solo routing, validation y response formatting
3. Repositorios: solo queries a DB, sin logica de negocio
4. DTOs: separar input (CreateDto) de output (ResponseDto)
5. Nunca exponer modelos de DB directamente en responses
6. Cada BR implementada tiene comentario con referencia: `// BR-NNN`
7. Migraciones: NUNCA alterar migraciones ya ejecutadas, crear nuevas
8. Transactions: usar para operaciones multi-tabla
