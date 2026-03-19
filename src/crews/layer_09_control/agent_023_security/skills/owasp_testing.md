# Skill: OWASP Testing

## Descripcion
Testeo de seguridad basado en OWASP Testing Guide. Verifica que la aplicacion
cumpla con los controles de seguridad minimos definidos por OWASP para
aplicaciones web y APIs.

## Responsabilidades
- Ejecutar tests de seguridad contra OWASP Top 10
- Verificar implementacion de controles de seguridad
- Validar configuracion de headers de seguridad
- Testear mecanismos de autenticacion y autorizacion
- Verificar manejo seguro de sesiones y tokens

## OWASP Testing Checklist

### Authentication Testing
| Test ID | Test | Que verificar |
|---------|------|--------------|
| AUTHN-01 | Password Policy | Minimo 12 chars, complejidad, no en breach list |
| AUTHN-02 | Account Lockout | Lockout despues de 5 intentos fallidos |
| AUTHN-03 | Token Management | JWT con expiracion, refresh token rotation |
| AUTHN-04 | Session Fixation | Session ID regenerado post-login |
| AUTHN-05 | Multi-factor | MFA disponible para operaciones sensibles |

### Authorization Testing
| Test ID | Test | Que verificar |
|---------|------|--------------|
| AUTHZ-01 | Role Enforcement | Cada endpoint verifica rol del usuario |
| AUTHZ-02 | IDOR Prevention | No se puede acceder a recursos de otro usuario por ID |
| AUTHZ-03 | Privilege Escalation | Usuario normal no puede acceder a endpoints admin |
| AUTHZ-04 | Function Level | Cada funcion de negocio tiene check de autorizacion |

### Input Validation Testing
| Test ID | Test | Que verificar |
|---------|------|--------------|
| INPUT-01 | SQL Injection | Queries parametrizadas, no string concatenation |
| INPUT-02 | XSS | Output encoding, CSP headers |
| INPUT-03 | Command Injection | No shell=True, inputs sanitizados |
| INPUT-04 | Path Traversal | No se puede acceder a archivos fuera de scope |
| INPUT-05 | Schema Validation | Todos los inputs validados contra schema |

### Configuration Testing
| Test ID | Test | Que verificar |
|---------|------|--------------|
| CONFIG-01 | TLS | HTTPS enforced, TLS 1.2+ |
| CONFIG-02 | Headers | CSP, X-Frame-Options, X-Content-Type-Options, HSTS |
| CONFIG-03 | Error Handling | No stack traces en produccion, error messages genericos |
| CONFIG-04 | CORS | Origins especificos, no wildcards en produccion |
| CONFIG-05 | Rate Limiting | Rate limiting en endpoints de auth y API |

## Input
```yaml
owasp_test_request:
  scope: "full" | "authentication" | "authorization" | "input" | "config"
  target: "src/api/"
  environment: "staging" | "code_review"
```

## Output
```json
{
  "owasp_test_results": {
    "timestamp": "2026-03-16T10:00:00Z",
    "total_tests": 20,
    "passed": 16,
    "failed": 3,
    "not_applicable": 1,
    "score": 80,
    "results": [
      {
        "test_id": "INPUT-01",
        "test_name": "SQL Injection",
        "status": "FAILED",
        "severity": "CRITICAL",
        "finding": "2 endpoints use string concatenation in SQL queries",
        "evidence": ["src/api/users/routes.py:23", "src/api/orders/routes.py:45"],
        "remediation": "Use parameterized queries with %s placeholders"
      }
    ]
  }
}
```

## Reglas
1. Tests CRITICAL que fallan bloquean release
2. Cada test debe tener evidencia (archivo + linea o HTTP request/response)
3. Tests se ejecutan en cada release candidate
4. Not Applicable debe justificarse (ej: no hay formularios web -> XSS N/A)
5. Score se calcula como passed / (total - not_applicable) * 100
6. Tests de regression: vulnerabilidades fixeadas se re-testean cada release
7. Nuevos endpoints requieren OWASP test antes de merge
8. Resultados se comparan con release anterior para detectar regresiones
9. False positives se documentan con justificacion
10. Checklist se actualiza cuando OWASP publica nueva version

## Ejemplo de Uso
```
1. Determinar scope de testing
2. Obtener lista de endpoints/modulos a testear
3. Ejecutar cada test del checklist
4. Recolectar evidencia de pass/fail
5. Calcular score
6. Compilar reporte
7. Publicar via message_bus
```
