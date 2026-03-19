# Skill: Secrets Audit

## Descripcion
Deteccion de secrets, credenciales, tokens y claves expuestas en el codebase,
configuracion y git history. Previene la exposicion accidental de informacion
sensible que podria comprometer la seguridad del sistema.

## Responsabilidades
- Escanear codebase completo en busca de secrets hardcodeados
- Verificar git history para secrets commiteados previamente
- Validar que .gitignore proteja archivos sensibles
- Verificar que variables de entorno se usen correctamente
- Recomendar rotacion de secrets expuestos

## Patrones de Deteccion

### API Keys
| Provider | Patron | Ejemplo |
|----------|--------|---------|
| AWS | AKIA[0-9A-Z]{16} | AKIAIOSFODNN7EXAMPLE |
| GitHub | ghp_[a-zA-Z0-9]{36} | ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx |
| Stripe | sk_live_[a-zA-Z0-9]{24,} | sk_live_EXAMPLE_PLACEHOLDER_ONLY |
| Google | AIza[0-9A-Za-z_-]{35} | AIzaSyDaGmWKa4JsXZ-HjGw7ISLn_3namBGewQe |
| Slack | xoxb-[0-9]{11}-[0-9A-Za-z]{24} | xoxb-00000000000-EXAMPLE_PLACEHOLDER_ |
| Anthropic | sk-ant-[a-zA-Z0-9-]{40,} | sk-ant-api03-xxxx... |

### Passwords y Tokens
```regex
password\s*=\s*["'][^"']+["']
secret\s*=\s*["'][^"']+["']
token\s*=\s*["'][^"']+["']
api_key\s*=\s*["'][^"']+["']
auth\s*=\s*["'][^"']+["']
```

### Private Keys
```regex
-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----
-----BEGIN PGP PRIVATE KEY BLOCK-----
```

### Connection Strings
```regex
(postgres|mysql|mongodb|redis)://[^:]+:[^@]+@
```

## Input
```yaml
secrets_audit_request:
  scope: "codebase" | "git_history" | "both"
  paths:
    - "src/"
    - "config/"
    - "scripts/"
    - ".github/"
  exclude:
    - "tests/fixtures/"
    - "docs/examples/"
  check_gitignore: true
```

## Output
```json
{
  "secrets_audit": {
    "timestamp": "2026-03-16T10:00:00Z",
    "files_scanned": 250,
    "secrets_found": 3,
    "git_history_secrets": 1,
    "findings": [
      {
        "type": "api_key",
        "provider": "AWS",
        "file": "src/config/settings.py",
        "line": 15,
        "value_masked": "AKIA****MPLE",
        "severity": "CRITICAL",
        "in_git_history": false,
        "action": "ROTATE immediately, move to environment variable"
      },
      {
        "type": "password",
        "provider": "database",
        "file": "docker-compose.yml",
        "line": 22,
        "value_masked": "super****word",
        "severity": "HIGH",
        "in_git_history": true,
        "first_committed": "2026-02-01",
        "action": "ROTATE password, remove from docker-compose, use .env file"
      }
    ],
    "gitignore_status": {
      "present": true,
      "missing_patterns": [".env.local", "*.pem"],
      "recommendation": "Add .env.local and *.pem to .gitignore"
    }
  }
}
```

## Reglas
1. Todo secret encontrado en codigo es CRITICAL (debe moverse a env vars o vault)
2. Secrets en git history requieren rotacion inmediata (el secret esta comprometido)
3. No reportar valores de ejemplo documentados (ej: "your-api-key-here")
4. No reportar test fixtures con datos ficticios (verificar que sean ficticios)
5. .env files NUNCA deben estar en el repositorio
6. .env.example SI puede estar pero con valores placeholder
7. Private keys en el repo son siempre CRITICAL
8. Connection strings con passwords son siempre HIGH
9. Verificar que .gitignore exista y cubra patrones sensibles
10. Secrets en CI/CD configs (.github/workflows) son CRITICAL

## Archivos de Alto Riesgo
Priorizar escaneo de estos archivos:
- `*.env`, `.env.*` (excepto .env.example)
- `settings.py`, `config.py`, `config.yaml`, `config.json`
- `docker-compose.yml`, `docker-compose.*.yml`
- `.github/workflows/*.yml`
- `Dockerfile`, `Dockerfile.*`
- `*.pem`, `*.key`, `*.p12`, `*.pfx`
- `credentials.json`, `service-account.json`

## Ejemplo de Uso
```
1. Listar archivos en scope con directory_read
2. Priorizar archivos de alto riesgo
3. Escanear cada archivo contra patrones de secrets
4. Verificar git history con git_tool para secrets removidos
5. Verificar .gitignore
6. Compilar reporte con acciones
7. Si hay CRITICAL: alertar inmediatamente via message_bus
8. Publicar reporte completo
```
