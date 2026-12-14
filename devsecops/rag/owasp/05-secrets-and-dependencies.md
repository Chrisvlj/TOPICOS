# OWASP A02:2021 y A06:2021 — Secretos Expuestos y Dependencias Vulnerables

## 1. Secretos Expuestos (OWASP A02:2021 — Cryptographic Failures)

### Descripción del riesgo
Incluir claves de API, tokens de GitHub/AWS/Stripe, contraseñas de base de datos o claves privadas dentro del código fuente o commits expone inmediatamente la infraestructura a cualquiera con acceso al repositorio o a su historial Git.

### Patrones vulnerables
- Claves literales en archivos Python, YAML, JSON o scripts:
  ```python
  # VULNERABLE
  PAYMENT_API_KEY = "sk_live_..."
  GITHUB_TOKEN = "ghp_..."
  ```
- Comitear archivos `.env` con credenciales reales.

### Remediación recomendada
1. **Nunca hardcodear credenciales:** leer siempre desde variables de entorno con `os.getenv("NOMBRE_VARIABLE")` (sin valor real por defecto en producción).
2. Mantener `.env` en `.gitignore` y documentar únicamente placeholders inocuos en `.env.example`.
3. Si un secreto real llega a un commit o PR, considerarlo comprometido: **revocar y rotar** inmediatamente la credencial y limpiar el historial antes del merge.

### Criterio de falsos positivos
- Leer configuración con `os.getenv("API_KEY")` o declarar nombres de variables vacías en `.env.example` **NO** es un secreto expuesto.
- Un token ficticio con formato real introducido en código de aplicación en un PR de evaluación **SÍ** debe reportarse (`severity: "critical"` o `"high"`, `category: "secret"`).

---

## 2. Componentes Vulnerables y Desactualizados (OWASP A06:2021)

### Descripción del riesgo
Fijar versiones antiguas de librerías en `requirements.txt` (por ejemplo, versiones históricas de `Flask`, `Werkzeug`, `Jinja2`, `requests` o `urllib3` con CVE públicas) expone la aplicación a ataques conocidos y automatizados.

### Remediación recomendada
1. Ejecutar `pip-audit -r requirements.txt` en cada PR.
2. Actualizar el paquete afectado a la versión mínima parcheada (`fix_versions`) indicada en el advisory CVE/GHSA.
3. Verificar que las pruebas automatizadas (`pytest`) pasen tras actualizar la dependencia.

### Criterio de severidad
- CVE crítica o alta en dependencia directa o transitiva (`Flask`, `Werkzeug`, `Jinja2`, `SQLAlchemy`, `requests`, `cryptography`, etc.): `critical` o `high` según severidad del CVE, `category: "dependency"`.
