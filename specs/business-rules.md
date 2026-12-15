# Spec: Business Rules (Reglas de Negocio y Controles de Seguridad)

## 1. Principio rector
> **El agente propone, las herramientas verifican y la persona decide.**

Ningún agente de IA tiene autoridad para aprobar ni fusionar código en `main`.

---

## 2. Reglas del Quality Gate (BR-QG)

| ID | Regla | Implementación |
| --- | --- | --- |
| **BR-QG-01** | Todo PR hacia `main` debe ejecutar pruebas unitarias (`pytest`) y el flujo de seguridad antes del merge. | `.github/workflows/security-quality-gate.yml` + Branch Protection (`Baseline Unit Tests`, `Security Quality Gate`) |
| **BR-QG-02** | Cualquier hallazgo confirmado con severidad `critical` o `high` **bloquea** el PR (`gate_decision = "BLOCK"`, exit code `1`). | `Validar JSON y Quality Gate` (n8n) + `evaluate_gate.py` (GitHub Actions) |
| **BR-QG-03** | Si no existen hallazgos `critical` ni `high`, el resultado es `PASS_WITH_MANUAL_APPROVAL` (exit code `0`), pero **siempre exige aprobación humana explícita**. | `requires_manual_approval: true` + `required_approving_review_count: 1` en `main` |
| **BR-QG-04** | **Política Fail-Closed:** si n8n no responde, agota timeout (`HTTP 524`), alcanza rate-limit (`HTTP 429`/`500`) o devuelve JSON inválido contra el schema, el Quality Gate **bloquea** el PR y publica los hallazgos deterministas. | `evaluate_gate.py` (`fail_closed_error=True`) |
| **BR-QG-05** | **Separación decisión/ejecución:** el cálculo final de `gate_decision` y `requires_approval: true` se impone en código determinista, independientemente de lo que escriba el LLM. | `Validar JSON y Quality Gate` + `evaluate_gate.py` |
| **BR-QG-06** | **Red de seguridad determinista:** los agentes no pueden ocultar silenciosamente hallazgos de Gitleaks ni `pip-audit`; solo pueden descartarse si se documentan explícitamente en `false_positives_filtered` con justificación técnica. | Nodo `Validar JSON y Quality Gate` en n8n |

---

## 3. Reglas de Seguridad del Propio Sistema (BR-SEC)

| ID | Regla | Implementación |
| --- | --- | --- |
| **BR-SEC-01** | **Autenticación fail-closed del webhook:** toda petición a `/webhook/pr-security-review` debe incluir `X-Webhook-Secret` validado en tiempo constante; si `DEVSECOPS_WEBHOOK_SECRET` no está configurado o no coincide, retorna `HTTP 401` (`Boolean(expectedSecret) && safeEqual(...)`). | `Autenticar y Cargar Skills` + `¿Webhook Autorizado?` |
| **BR-SEC-02** | **Defensa contra Prompt Injection:** título, archivos cambiados, diff, `requirements.txt` y salidas del PR se sanitizan con `sanitizeUntrusted()` para neutralizar cierres prematuros `<UNTRUSTED_PR_DATA>` / `</UNTRUSTED_PR_DATA>` (case-insensitive) antes de envolverlos en los delimitadores, y los 3 `SKILL.md` ordenan tratarlos estrictamente como datos. | `skills/*/SKILL.md` + `Autenticar y Cargar Skills` |
| **BR-SEC-03** | **No exposición de secretos en reportes:** cualquier secreto detectado por Gitleaks se redacta (`ghp_****ab`) antes de enviarlo al LLM, guardarlo en logs o comentarlo en el PR. | `redact_secret()` en `evaluate_gate.py` + `skills/secrets-and-deps/SKILL.md` |
| **BR-SEC-04** | **Principio de privilegio mínimo y credenciales fuera de Git:** `.env` y `.env.devsecops` están en `.gitignore`. El GitHub PAT usado por **GitHub Remote MCP** en los Agentes 1 y 2 tiene alcance únicamente de lectura contextual sobre `Chrisvlj/TOPICOS` (`Contents: Read`, `Metadata: Read`, `Pull requests: Read`), mientras que la publicación/actualización del comentario en el PR se ejecuta desde GitHub Actions (`actions/github-script` con `GITHUB_TOKEN` efímero, manteniendo `DEVSECOPS_POST_COMMENT_FROM_N8N=false`). | `.gitignore` + Fine-Grained PAT + `security-quality-gate.yml` |
| **BR-SEC-05** | **Skills como código:** las instrucciones de los 3 agentes residen en `skills/*/SKILL.md`, versionadas en Git y montadas en solo lectura (`/data/skills:ro`) dentro de n8n. | `docker-compose.devsecops.yml` + `skills/` |
| **BR-SEC-06** | **Confinamiento de escenarios vulnerables:** las ramas `test/*` vulnerables nunca se fusionan a `main` y la aplicación no se despliega a producción. | Branch Protection (`enforce_admins: true`) + `docs/PR_SCENARIOS.md` |
| **BR-SEC-07** | **Trazabilidad de costo por ejecución:** cada reporte registra `metrics.estimated_cost_usd` (`>= 0`, `$0.00` con modelos `:free` o `DEVSECOPS_ESTIMATED_COST_USD` para modelos de pago) en `validated_report` y en la vista `v_pr_review_metrics`. | `Validar JSON y Quality Gate` + `evaluate_gate.py` + `v_pr_review_metrics` |

---

## 4. Reglas de Negocio de la App Base (`VulnStore`)

- **BR-APP-01:** Solo productos con `active = True` aparecen en el catálogo público y el detalle.
- **BR-APP-02:** El registro exige contraseñas de al menos 10 caracteres almacenadas exclusivamente con hash (`werkzeug.security.generate_password_hash`).
- **BR-APP-03:** El carrito y checkout validan disponibilidad y stock (`1 <= quantity <= product.stock`), descontando inventario al confirmar el pedido.
- **BR-APP-04:** Un usuario autenticado solo puede consultar sus propios pedidos (`/orders/<order_id>` filtrado por `user_id = current_user.id`).
- **BR-APP-05:** El panel `/admin/*` exige autenticación y rol `admin` (`@admin_required`, HTTP `403` para clientes).
- **BR-APP-06:** Todos los formularios que modifican estado están protegidos con `CSRFProtect` (Flask-WTF) y cookies `HttpOnly` + `SameSite=Lax`.
