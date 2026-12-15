# Spec: Acceptance Criteria (Criterios de Aceptación)

## AC-01 — Detección de vulnerabilidades OWASP (SQLi / XSS / IDOR / Auth / CSRF)
- **Given** un Pull Request contra `main` que introduce código vulnerable en `VulnStore` (por ejemplo `test/sql-injection` en `app/routes/store.py` o `test/idor` en `app/routes/orders.py`).
- **When** GitHub Actions ejecuta `Security Quality Gate` y envía el diff + hallazgos de Semgrep a n8n.
- **Then** el sistema devuelve un JSON válido (`schema_valid = true`) con al menos un hallazgo `category: "owasp"` de severidad `critical` o `high`, evidencia `archivo:línea`, referencia OWASP obtenida vía RAG, propuesta de código corregido y decisión `gate_decision = "BLOCK"` (status check en rojo).
- **Estado:** **Verificado en vivo** en PR #1 (`test/sql-injection`: `CRITICAL`, `39.96 s`, `schema_valid = true`) y PR #13 (`test/idor`: `HIGH`, `26.48 s`, `Semgrep = 0`, detección semántica del Agente OWASP + RAG).

## AC-02 — Detección y redacción segura de secretos expuestos
- **Given** un Pull Request que introduce un token o clave literal reconocible (`test/exposed-secret`).
- **When** Gitleaks analiza el rango de commits del PR y el Agente de Secretos evalúa el hallazgo.
- **Then** el sistema clasifica el hallazgo como `category: "secret"` (`critical`), bloquea el PR (`BLOCK`), **nunca expone el secreto completo** en comentarios ni logs (valor redactado) y propone usar `os.getenv()` + rotación de credenciales.
- **Estado:** **Verificado en vivo** en PR #11 (`test/exposed-secret`: `BLOCK`, `50.26 s`, `schema_valid = true`, secreto redactado `AKIA****1X` y detección adicional de clave custom en línea 10).

## AC-03 — Detección de dependencias Python vulnerables
- **Given** un Pull Request que fija en `requirements.txt` una versión de paquete con CVE conocida (`test/vulnerable-dependency`).
- **When** `pip-audit` analiza `requirements.txt` y el Agente de Secretos y Dependencias evalúa el reporte.
- **Then** el sistema genera un hallazgo `category: "dependency"` sin duplicados por CVE, incluye el identificador CVE/GHSA y la versión parcheada (`fix_versions`) y bloquea el merge (`BLOCK`).
- **Estado:** **Verificado en vivo** en PR #12 (`test/vulnerable-dependency`: `BLOCK`, `57.77 s`, `schema_valid = true`, 3 CVEs reales detectadas en `requests==2.31.0`: `CVE-2024-35195`, `CVE-2024-47081`, `CVE-2026-25645` con remediación `requests>=2.33.0`).

## AC-04 — Escenario negativo sin falsos positivos bloqueantes
- **Given** un Pull Request con cambios seguros (por ejemplo `test/safe-query`, usando ORM parametrizado en `app/routes/store.py`).
- **When** el flujo completo (escáneres + 3 agentes + RAG) finaliza.
- **Then** `Baseline Unit Tests` pasa en verde, `Security Quality Gate` devuelve `findings: []`, `gate_decision = "PASS_WITH_MANUAL_APPROVAL"` (check en verde) y el comentario indica `APROBADO (PENDIENTE REVISION MANUAL)`.
- **Estado:** **Verificado en vivo** en PR #2 (`test/safe-query`, `16.43 s`, `0` hallazgos).

## AC-05 — Seguridad del webhook y política Fail-Closed
- **Given** una llamada al webhook de n8n sin `X-Webhook-Secret` válido.
- **When** llega a `POST /webhook/pr-security-review`.
- **Then** n8n responde `HTTP 401` sin invocar ningún agente LLM. (**Verificado en vivo.**)
- **Given** una indisponibilidad, timeout o respuesta con schema inválido desde n8n.
- **When** `evaluate_gate.py` evalúa la respuesta.
- **Then** el script fuerza `gate_decision = "BLOCK"` (fail-closed) y publica los resultados deterministas de respaldo. (**Verificado en vivo y en `tests/test_evaluate_gate.py`.**)

## AC-06 — Trazabilidad y aprobación humana obligatoria
- **Given** cualquier ejecución completada en n8n.
- **When** el flujo concluye.
- **Then** se inserta un registro en `pr_review_runs` visible en `v_pr_review_metrics` (PR, rama, SHA, decisión, conteos, duración y modelo), y GitHub Branch Protection impide el merge sin `1` aprobación manual humana (`enforce_admins: true`). (**Verificado en vivo.**)
