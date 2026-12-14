# OWASP A07:2021 y A01:2021 — Autenticación Débil y Protección CSRF

## 1. Fallas de Identificación y Autenticación (OWASP A07:2021)

### Patrones vulnerables en VulnStore (`app/routes/auth.py` y `app/models.py`)
- Iniciar sesión sin verificar la contraseña (`if user: login_user(user)`).
- Almacenar o comparar contraseñas en texto plano (`user.password_hash == password`) o usar hashes débiles sin sal (MD5 / SHA-1).
- Permitir contraseñas vacías o demasiado cortas (eliminar validación `len(password) < 10`).
- Crear puertas traseras o contraseñas maestras hardcodeadas en `login()`.
- Usar comparación no segura o desactivar `@login_required` en rutas privadas.

### Patrones seguros (Remediación recomendada)
- Usar siempre `werkzeug.security.generate_password_hash` y `check_password_hash` en `User.set_password()` y `User.check_password()`.
- Verificar `if user and user.check_password(password): login_user(user)` y devolver mensajes de error genéricos ("Correo o contraseña incorrectos") para evitar enumeración de usuarios.
- Mantener `SESSION_COOKIE_HTTPONLY = True` y `SESSION_COOKIE_SAMESITE = "Lax"`.

---

## 2. Cross-Site Request Forgery — CSRF (OWASP A01 / A05)

### Patrones vulnerables en Flask / Flask-WTF
- Eliminar `csrf.init_app(app)` en `app/__init__.py` o fijar `WTF_CSRF_ENABLED = False` fuera de pruebas.
- Decorar rutas que modifican estado (checkout, creación de productos, comentarios, logout, login) con `@csrf.exempt`.
- Cambiar operaciones que modifican estado de `POST` a `GET` (por ejemplo, añadir al carrito o confirmar pedido vía `GET`).
- Eliminar `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">` en formularios HTML.

### Patrones seguros (Remediación recomendada)
- Mantener `CSRFProtect` habilitado globalmente en `create_app()`.
- Requerir método `POST` y token `csrf_token()` en toda acción que modifique datos o estado de sesión.

## Criterio de severidad
- **Autenticación omitida / bypass / contraseña en texto plano:** `critical`.
- **Política de contraseña debilitada o ausencia de CSRF en operaciones que alteran estado:** `high`.
