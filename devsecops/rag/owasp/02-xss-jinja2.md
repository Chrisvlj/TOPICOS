# OWASP A03:2021 — Cross-Site Scripting (XSS en Flask / Jinja2)

## Descripción del riesgo
Cross-Site Scripting (XSS) ocurre cuando una aplicación inserta datos no confiables en una página HTML sin el escape contextual adecuado. En VulnStore, los comentarios de productos y la búsqueda de catálogo son vectores típicos de XSS almacenado o reflejado, permitiendo robar sesiones o ejecutar acciones arbitrarias en el navegador de otros usuarios o administradores.

## Patrones vulnerables en Flask / Jinja2
- Usar el filtro `|safe` en plantillas Jinja2 sobre contenido ingresado por usuarios (por ejemplo comentarios o términos de búsqueda):
  ```jinja2
  {# VULNERABLE #}
  <p>{{ comment.body | safe }}</p>
  <p>Resultados para: {{ term | safe }}</p>
  ```
- Envolver texto del usuario con `markupsafe.Markup(...)` en Python antes de renderizarlo.
- Usar bloques `{% autoescape false %}` en plantillas `.html`.
- Construir HTML manualmente en rutas Python concatenando `request.args` o `request.form` y devolverlo sin escape.

## Patrones seguros (Remediación recomendada)
1. **Mantener el autoescape de Jinja2** (activo por defecto en archivos `.html` de Flask) sin aplicar `|safe`:
   ```jinja2
   {# SEGURO #}
   <p>{{ comment.body }}</p>
   ```
2. Si se requiere texto enriquecido en el futuro, sanitizar estrictamente en servidor con una lista blanca (ej. `bleach` o `nh3`) antes de almacenar/renderizar.
3. Mantener `SESSION_COOKIE_HTTPONLY = True` como defensa en profundidad para dificultar el robo de cookies por script.

## Criterio de severidad y falsos positivos
- **Severidad:** `high` para XSS almacenado (como comentarios en fichas de producto) o XSS reflejado sin mitigación.
- **Falso positivo común:** `{{ comment.body }}` en una plantilla `.html` estándar de Flask con Jinja2 está escapado automáticamente y **no** es vulnerable a XSS.
