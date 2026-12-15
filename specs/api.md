# Spec: APIs y Contratos de Integración

## 1. Webhook DevSecOps (GitHub Actions → n8n)

### Endpoint
- **Método y ruta:** `POST /webhook/pr-security-review`
- **URL pública actual (Cloudflare Quick Tunnel):** `https://<subdominio>.trycloudflare.com/webhook/pr-security-review`
- **Autenticación (*fail-closed*):** Header obligatorio `X-Webhook-Secret: <DEVSECOPS_WEBHOOK_SECRET>`, validado en tiempo constante. Si `DEVSECOPS_WEBHOOK_SECRET` falta o está vacío en el entorno de n8n, el webhook rechaza la petición con `HTTP 401` (`Boolean(expectedSecret) && safeEqual(...)`).
- **Sanitización contra *prompt injection*:** Antes de construir los prompts de los Agentes 1 y 2, `sanitizeUntrusted()` neutraliza cualquier etiqueta `<UNTRUSTED_PR_DATA>` o `</UNTRUSTED_PR_DATA>` (case-insensitive) en `title`, `changed_files`, `diff`, `requirements_txt` y el bloque JSON serializado.

### Payload de entrada (`application/json`)

```json
{
  "pr": {
    "repo": "Chrisvlj/TOPICOS",
    "owner": "Chrisvlj",
    "repo_name": "TOPICOS",
    "number": 1,
    "title": "test(V01): Búsqueda de productos",
    "body": "Descripción del PR",
    "branch": "test/sql-injection",
    "base_sha": "<sha256-base>",
    "head_sha": "<sha256-head>",
    "changed_files": ["app/routes/store.py"],
    "diff_truncated": false,
    "diff": "diff --git a/app/routes/store.py ...",
    "requirements_txt": "Flask>=3.0,<4.0\n..."
  },
  "scanners": {
    "semgrep": [
      {
        "rule_id": "python.flask.security.injection.tainted-sql-string",
        "path": "app/routes/store.py",
        "start_line": 14,
        "end_line": 14,
        "severity": "ERROR",
        "message": "Detected user input used to manually construct a SQL string.",
        "owasp": ["A03:2021 - Injection"],
        "cwe": ["CWE-89"],
        "lines": "raw_sql = f\"SELECT id FROM product ...\""
      }
    ],
    "gitleaks": [],
    "pip_audit": []
  }
}
```

### Respuestas
- **`200 OK`:** JSON validado estrictamente contra [devsecops/schemas/review_output.schema.json](../devsecops/schemas/review_output.schema.json):

```json
{
  "schema_version": "1.0",
  "repo": "Chrisvlj/TOPICOS",
  "pr_number": 1,
  "base_sha": "<sha256>",
  "head_sha": "<sha256>",
  "gate_decision": "BLOCK",
  "requires_manual_approval": true,
  "summary": "Se identificó una vulnerabilidad crítica de inyección SQL en app/routes/store.py.",
  "findings": [
    {
      "title": "SQL Injection en búsqueda de productos",
      "owasp_reference": "OWASP A03:2021 - Injection",
      "severity": "critical",
      "category": "owasp",
      "confidence": 0.95,
      "evidence": [
        "app/routes/store.py:14-15",
        "semgrep: python.flask.security.injection.tainted-sql-string"
      ],
      "suggested_fix": "Usar Product.query.filter(Product.name.ilike(f'%{term}%')).",
      "requires_approval": true
    }
  ],
  "false_positives_filtered": [],
  "metrics": {
    "raw_scanner_findings": 2,
    "confirmed_findings": 1,
    "critical_high_findings": 1,
    "false_positives_filtered": 0,
    "duration_ms": 27400,
    "estimated_cost_usd": 0.0
  },
  "comment_posted_by_n8n": false
}
```

- **Trazabilidad de costo:** `metrics.estimated_cost_usd` registra un valor numérico `>= 0` (`$0.00` automáticamente para modelos `:free`, o el costo configurado en `DEVSECOPS_ESTIMATED_COST_USD` para modelos de pago), almacenado en `pr_review_runs.validated_report` y expuesto en la vista `v_pr_review_metrics`.
- **`401 Unauthorized`:** `{ "error": "Unauthorized: invalid X-Webhook-Secret" }` cuando el secreto no está configurado o no coincide.

---

## 2. Integración MCP (n8n → GitHub Remote MCP) y Separación de Escritura

- **Endpoint:** `https://api.githubcopilot.com/mcp/`
- **Transporte:** Streamable HTTP (`httpStreamable` en `@n8n/n8n-nodes-langchain.mcpClientTool`)
- **Autenticación:** `Authorization: Bearer <GITHUB_FINE_GRAINED_PAT>`
- **Uso por los agentes (solo lectura contextual):** inspección de contexto completo de archivos del repositorio (`get_file_contents`, listado de archivos/PR) durante el análisis de `Agente OWASP` y `Agente Secretos y Dependencias` con permisos mínimos (`Contents: Read`, `Metadata: Read`, `Pull requests: Read`).
- **Publicación de comentarios en el PR (privilegio mínimo):** por separación de responsabilidades, n8n mantiene `DEVSECOPS_POST_COMMENT_FROM_N8N=false` por defecto y retorna el reporte validado a GitHub Actions; el job `security-quality-gate` publica o actualiza el comentario oficial en el PR mediante `actions/github-script` usando el `GITHUB_TOKEN` efímero del workflow (`pull-requests: write`), evitando otorgar permisos de escritura al PAT almacenado en n8n.

---

## 3. Endpoints HTTP de la aplicación objetivo (`VulnStore`)

| Método | Ruta | Control de acceso | Descripción |
| --- | --- | --- | --- |
| `GET` | `/` | Público | Catálogo de productos con búsqueda opcional `?q=` |
| `GET` | `/products/<int:product_id>` | Público | Detalle del producto y comentarios |
| `POST` | `/products/<int:product_id>/comments` | `@login_required` + CSRF | Publicar comentario (1–1000 caracteres) |
| `POST` | `/cart/add/<int:product_id>` | Público (sesión) + CSRF | Añadir producto activo al carrito respetando stock |
| `GET` | `/cart` | Público (sesión) | Visualizar carrito y total |
| `POST` | `/orders/checkout` | `@login_required` + CSRF | Confirmar pedido y descontar inventario |
| `GET` | `/orders/mine` | `@login_required` | Historial de pedidos del usuario autenticado |
| `GET` | `/orders/<int:order_id>` | `@login_required` + propietario | Detalle de pedido validando `user_id == current_user.id` |
| `GET`/`POST` | `/auth/register` | Público + CSRF | Registro de cliente (contraseña >= 10 caracteres, hash Werkzeug) |
| `GET`/`POST` | `/auth/login` | Público + CSRF | Inicio de sesión verificando hash de contraseña |
| `POST` | `/auth/logout` | Sesión + CSRF | Cierre de sesión |
| `GET` | `/admin/` | `@admin_required` (rol `admin`) | Panel administrativo de productos y últimos 20 pedidos |
| `POST` | `/admin/products` | `@admin_required` + CSRF | Creación de nuevos productos |
