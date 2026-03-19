# Skill: Security Review

## Descripcion
Revision de seguridad enfocada en detectar vulnerabilidades comunes
en el codigo del Code Generator. Cubre OWASP Top 10, secrets exposure,
autenticacion/autorizacion, y seguridad de datos.

## Responsabilidades
- Detectar vulnerabilidades de seguridad en el codigo
- Clasificar vulnerabilidades por severidad (CRITICAL, HIGH, MEDIUM, LOW)
- Proveer remediation guidance para cada vulnerabilidad
- Verificar compliance con politicas de seguridad
- Escalar CRITICAL al CTO inmediatamente

## Categorias de Revision

### 1. Secrets Exposure
```
BUSCAR:
- Strings que parecen API keys: /[A-Za-z0-9]{32,}/
- Strings que parecen passwords: /password\s*=\s*["'][^"']+["']/i
- Strings que parecen tokens: /token\s*=\s*["'][^"']+["']/i
- Strings que parecen connection strings: /postgres:\/\/|mysql:\/\/|mongodb:\/\//
- Archivos .env committeados

SEVERIDAD: CRITICAL
FIX: Usar variables de entorno, rotar credencial expuesta
```

### 2. Injection (SQL, NoSQL, Command)
```
BUSCAR:
- String concatenation en queries: `SELECT * FROM users WHERE id = '${id}'`
- Template literals en queries sin parametrizar
- exec() o eval() con input del usuario
- child_process.exec() con input sin sanitizar

SEVERIDAD: CRITICAL
FIX: Usar parameterized queries, ORM methods, input sanitization
```

### 3. Cross-Site Scripting (XSS)
```
BUSCAR:
- innerHTML con datos del usuario
- dangerouslySetInnerHTML sin sanitizacion
- document.write() con input externo
- Interpolacion directa de datos en HTML

SEVERIDAD: HIGH
FIX: Usar textContent, sanitize-html, framework's built-in escaping
```

### 4. Autenticacion y Autorizacion
```
VERIFICAR:
- Endpoints protegidos tienen middleware de auth
- JWT tokens tienen expiracion razonable (< 24h)
- Refresh tokens rotan al usarse
- Passwords hasheados con bcrypt/argon2 (NO md5/sha1)
- Brute force protegido con rate limiting
- Session invalidation en logout

SEVERIDAD: HIGH-CRITICAL
FIX: Agregar middleware, usar bcrypt, implementar rate limiting
```

### 5. Insecure Direct Object Reference (IDOR)
```
BUSCAR:
- Endpoints que acceden a recursos por ID sin verificar ownership
- /api/users/:id sin verificar que el user actual puede ver ese user
- /api/documents/:id sin verificar permisos

SEVERIDAD: HIGH
FIX: Agregar ownership check en cada acceso a recurso
```

### 6. Data Exposure
```
BUSCAR:
- Modelos de DB retornados directamente en API responses
- Campos sensibles no excluidos (password, token, ssn)
- Error messages que exponen stack traces o DB details
- Logs que contienen datos sensibles

SEVERIDAD: MEDIUM-HIGH
FIX: Usar DTOs, excluir campos sensibles, sanitizar error messages
```

### 7. Configuracion Insegura
```
VERIFICAR:
- CORS no es "*" en produccion
- HTTPS forzado
- Security headers presentes (CSP, HSTS, X-Frame-Options)
- Cookie flags: HttpOnly, Secure, SameSite
- Debug mode desactivado en produccion

SEVERIDAD: MEDIUM
FIX: Configurar correctamente segun best practices
```

## Formato de Hallazgo de Seguridad
```json
{
  "id": "SEC-001",
  "severity": "CRITICAL",
  "category": "Secrets Exposure",
  "file": "src/config/database.ts",
  "line": 12,
  "description": "Database password hardcodeado en el codigo fuente",
  "code_snippet": "password: 'supersecret123'",
  "remediation": "Mover a variable de entorno DATABASE_PASSWORD",
  "reference": "OWASP A07:2021 - Security Misconfiguration",
  "cwe": "CWE-798: Use of Hard-coded Credentials"
}
```

## Reglas
1. CRITICAL de seguridad = REJECT inmediato del PR
2. Secrets expuestos requieren rotacion inmediata de la credencial
3. Toda vulnerabilidad tiene remediation guidance concreta
4. No aprobar PR con vulnerabilidades HIGH+ sin correccion
5. Escalar CRITICAL al CTO via message bus inmediatamente
6. Referenciar OWASP y CWE en cada hallazgo
7. Verificar que fixes anteriores no fueron revertidos (regression)
