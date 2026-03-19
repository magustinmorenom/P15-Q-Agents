# Skill: Dependency Security

## Descripcion
Analisis de seguridad de dependencias externas del proyecto. Verifica
versiones contra bases de datos de CVEs, detecta dependencias abandonadas
o comprometidas, y recomienda acciones de remediacion.

## Responsabilidades
- Inventariar todas las dependencias directas y transitivas
- Verificar cada dependencia contra CVE/NVD databases
- Detectar dependencias abandonadas o sin mantenimiento
- Identificar riesgo de supply chain attacks
- Recomendar upgrades o reemplazos seguros

## Fuentes de Vulnerabilidades
1. **NVD (National Vulnerability Database)**: CVEs oficiales
2. **GitHub Security Advisories**: Vulnerabilidades reportadas en GitHub
3. **PyPI/npm Advisory Databases**: Advisories especificas por ecosistema
4. **Snyk Vulnerability DB**: Base de datos comercial de referencia

## Input
```yaml
dependency_security_check:
  files:
    - "pyproject.toml"
    - "requirements.txt"
    - "package.json"
    - "package-lock.json"
  check_transitive: true
  check_abandoned: true
  abandoned_threshold_months: 12
```

## Output
```json
{
  "dependency_security": {
    "timestamp": "2026-03-16T10:00:00Z",
    "total_direct": 45,
    "total_transitive": 230,
    "vulnerable": {
      "critical": 0,
      "high": 1,
      "medium": 3,
      "low": 5
    },
    "details": [
      {
        "package": "requests",
        "current_version": "2.28.0",
        "cve": "CVE-2026-1234",
        "severity": "HIGH",
        "description": "SSRF vulnerability in redirect handling",
        "affected_versions": "<2.31.0",
        "fix_version": "2.31.0",
        "our_usage_affected": true,
        "explanation": "We use requests with redirect following enabled",
        "action": "UPGRADE to 2.31.0+"
      }
    ],
    "abandoned": [
      {
        "package": "old-lib",
        "last_release": "2024-06-15",
        "months_inactive": 21,
        "action": "REPLACE with maintained alternative"
      }
    ],
    "supply_chain_risks": [
      {
        "package": "tiny-util",
        "risk": "Single maintainer, no 2FA on npm account",
        "mitigation": "Pin exact version, verify checksums"
      }
    ]
  }
}
```

## Reglas
1. CVEs con severity CRITICAL o HIGH son bloqueantes para release
2. Verificar si el CVE aplica a nuestro uso (no todo CVE nos afecta)
3. Si fix no disponible: documentar mitigacion o aceptar riesgo con justificacion
4. Dependencias abandonadas >18 meses: buscar reemplazo activamente
5. Lockfiles deben estar committed y verificados
6. Verificar checksums de dependencias descargadas
7. No permitir instalacion de dependencias desde registros no oficiales
8. Transitive dependencies heredan la severidad mas alta de su cadena
9. Escaneo se ejecuta en cada PR que modifique archivos de dependencias
10. Mantener whitelist de dependencias evaluadas y aprobadas

## Metricas
- **Vulnerable Dependencies Rate**: deps_with_cves / total_deps
- **Mean Time to Patch**: promedio de dias entre CVE disclosure y upgrade
- **Abandoned Dependencies Rate**: deps_abandoned / total_deps
- **Supply Chain Risk Score**: basado en # de single-maintainer deps

## Ejemplo de Uso
```
1. Leer archivos de dependencias con file_read
2. Parsear dependencias y versiones
3. Para cada dependencia, buscar CVEs con web_search
4. Evaluar si el CVE aplica a nuestro uso
5. Verificar estado de mantenimiento
6. Evaluar riesgo de supply chain
7. Compilar reporte con acciones
8. Publicar via message_bus
```
