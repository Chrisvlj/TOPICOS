# OWASP A01:2021 — Broken Access Control e IDOR

## Descripción del riesgo
El control de acceso roto (Broken Access Control) ocurre cuando la aplicación no valida en el servidor que el usuario autenticado tenga permiso para acceder a un recurso o ejecutar una acción. Un caso frecuente es **IDOR (Insecure Direct Object Reference)**: consultar o modificar un registro por su identificador numérico (`/orders/<order_id>`) sin comprobar que pertenezca al usuario actual.

## Patrones vulnerables en VulnStore
1. **IDOR en pedidos (`app/routes/orders.py`):**
   ```python
   # VULNERABLE: cualquier usuario autenticado puede ver el pedido de otro cambiando order_id
   @bp.get("/<int:order_id>")
   @login_required
   def detail(order_id):
       order = Order.query.filter_by(id=order_id).first_or_404()
       return render_template("order_detail.html", order=order)
   ```
2. **Falta de verificación de rol en panel administrativo (`app/routes/admin.py`):**
   - Retirar `@admin_required` o comprobar únicamente `@login_required` sin verificar `current_user.role == "admin"`.
   - Confiar en campos ocultos de formulario o parámetros de query (`?role=admin`) en lugar de la sesión del servidor.

## Patrones seguros (Remediación recomendada)
1. **Validar pertenencia del recurso en la consulta:**
   ```python
   # SEGURO
   @bp.get("/<int:order_id>")
   @login_required
   def detail(order_id):
       order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
       return render_template("order_detail.html", order=order)
   ```
2. **Aplicar control de acceso basado en roles (RBAC) en servidor:** mantener el decorador `@admin_required` que retorna HTTP `403` si `current_user.role != "admin"`.

## Criterio de severidad y falsos positivos
- **Severidad:** `high` para IDOR en pedidos/datos de usuarios; `critical` si se expone el panel `/admin` a usuarios sin rol administrativo.
- **Nota de detección:** Semgrep frecuentemente **no** detecta IDOR de lógica de negocio; el agente OWASP debe inspeccionar explícitamente todas las consultas por ID en el diff.
