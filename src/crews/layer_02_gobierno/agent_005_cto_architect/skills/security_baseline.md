# Skill: Security Baseline

## Descripcion
Definicion del baseline de seguridad que todo componente del sistema debe
cumplir. Establece los requisitos minimos de autenticacion, autorizacion,
sanitizacion, encriptacion, y auditoria.

## Categorias de Seguridad

### 1. Autenticacion
- Autenticacion requerida para todo endpoint excepto /health y /docs
- Tokens JWT con expiracion maxima de 1 hora
- Refresh tokens con expiracion maxima de 7 dias
- MFA obligatorio para acceso administrativo
- No almacenar passwords en plain text — bcrypt con cost >= 12

### 2. Autorizacion
- RBAC (Role-Based Access Control) para todo recurso
- Principio de menor privilegio: cada agente solo accede a lo que necesita
- Permisos verificados en cada request (no cachear permisos > 5 min)
- Admin actions requieren audit log entry

### 3. Sanitizacion de Input
- Todo input del usuario sanitizado antes de procesamiento
- No confiar en datos del frontend — revalidar en backend
- SQL injection prevention: usar parametrized queries SIEMPRE
- XSS prevention: escape HTML en outputs
- Path traversal prevention: validar paths contra whitelist

### 4. Encriptacion
- HTTPS obligatorio para todo trafico externo (TLS 1.3)
- Datos sensibles encriptados at-rest (AES-256)
- Secrets almacenados en vault (no en codigo, no en env vars en produccion)
- API keys con rotacion automatica cada 90 dias

### 5. Auditoria
- Todo acceso a datos sensibles genera audit log
- Audit logs inmutables (append-only)
- Retencion minima de audit logs: 1 ano
- Incluir: who, what, when, where (IP), result

### 6. Dependencias
- Scan de vulnerabilidades en cada build (Snyk, Dependabot)
- No mergear con vulnerabilidades HIGH o CRITICAL
- Actualizar dependencias con CVE en < 48 horas
- Revisar dependencias nuevas antes de instalar

## Reglas para Agentes
```
1. Agentes NO deben almacenar credentials en su memoria/contexto
2. Agentes NO deben loguear tokens, passwords, o datos sensibles
3. Agentes deben usar las tools autorizadas — no acceso directo a DB
4. Agentes deben reportar cualquier anomalia de seguridad a agent_023
5. El agente Security (agent_023) valida compliance del baseline
```

## Checklist de Seguridad por Componente
- [ ] Autenticacion implementada
- [ ] Autorizacion por recurso
- [ ] Input sanitizado
- [ ] No secrets hardcoded
- [ ] Audit logging activo
- [ ] Dependency scan limpio
- [ ] HTTPS configurado
- [ ] Error messages no exponen internals

## Excepciones
Toda excepcion al baseline requiere:
1. ADR documentando la excepcion
2. Aprobacion del CTO (agent_005) y Security (agent_023)
3. Plan de mitigacion del riesgo aceptado
4. Fecha de revision (maxima 90 dias)

## Metricas de Exito
- 100% de endpoints con autenticacion (excepto whitelist)
- 0 secrets en codigo fuente
- Scan de dependencias en cada build
- 0 vulnerabilidades HIGH/CRITICAL sin resolver en > 48h
