# OWASP A03:2021 — Injection (SQL Injection en Python / Flask / SQLAlchemy)

## Descripción del riesgo
La inyección SQL (SQLi) ocurre cuando datos controlados por el usuario se concatenan o interpolan directamente dentro de una consulta SQL antes de enviarla al motor de base de datos. Un atacante puede alterar la lógica de la consulta para leer registros no autorizados (como cuentas de usuarios y hashes), modificar datos o eludir filtros.

## Patrones vulnerables en VulnStore (Flask + SQLAlchemy)
- Construir consultas SQL con f-strings, `.format()`, `%` o concatenación `+`:
  ```python
  # VULNERABLE
  sql = f"SELECT * FROM product WHERE name LIKE '%{term}%'"
  rows = db.session.execute(text(sql)).fetchall()
  ```
- Pasar cadenas interpoladas a `cursor.execute(...)` o `db.session.execute(text(...))`.

## Patrones seguros (Remediación recomendada)
1. **Usar el ORM de SQLAlchemy** con filtros parametrizados (estándar en VulnStore):
   ```python
   # SEGURO
   query = Product.query.filter_by(active=True)
   if term:
       query = query.filter(Product.name.ilike(f"%{term}%"))
   products = query.order_by(Product.name).all()
   ```
2. **Si es imprescindible usar SQL con `text()`**, emplear siempre parámetros ligados (`bind parameters`):
   ```python
   # SEGURO
   stmt = text("SELECT * FROM product WHERE active = 1 AND name LIKE :term")
   rows = db.session.execute(stmt, {"term": f"%{term}%"}).fetchall()
   ```

## Criterio de severidad y falsos positivos
- **Severidad:** `critical` cuando entrada HTTP (`request.args`, `request.form`, parámetros de ruta) llega sin parametrización a una sentencia SQL ejecutable.
- **Falso positivo común:** `Product.name.ilike(f"%{term}%")` dentro del ORM de SQLAlchemy **es seguro** porque SQLAlchemy envía el valor como parámetro ligado, aunque use un f-string para añadir `%` alrededor del término.
