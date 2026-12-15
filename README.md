# VulnStore — Revisión Automatizada de Seguridad en Pull Requests con Agentes de IA

**Proyecto Final — Tópicos Especiales II (U.T.P. – F.I.S.C., `1GS-241 II 2026`)**  
**Estudiante:** Christian Valdespino (`8-1014-2353`)  
**Docente:** Prof. Regis Rivera  
**Principio de diseño:** *el agente propone, las herramientas verifican y la persona decide.*

---

## Descripción del proyecto

Este repositorio implementa un flujo DevSecOps automatizado que revisa cada **Pull Request** hacia `main` sobre la aplicación web de laboratorio **VulnStore** (Python / Flask / SQLAlchemy / SQLite / Jinja2) para detectar:
1. **Vulnerabilidades OWASP** (SQL Injection, XSS, IDOR, autenticación débil, CSRF).
2. **Secretos y credenciales expuestas** en el código o historial del PR.
3. **Dependencias Python vulnerables** (`requirements.txt`).

El flujo combina **escáneres deterministas sin IA** (**Semgrep** *diff-aware*, **Gitleaks** y **`pip-audit`** en GitHub Actions) con **3 agentes especializados en n8n** —cada uno gobernado por su propio `SKILL.md`—, apoyados en **RAG sobre guías OWASP** (`PostgreSQL 16 + pgvector`) y **GitHub Remote MCP** (`https://api.githubcopilot.com/mcp/`). La salida se valida contra un **JSON Schema estricto** bajo política *fail-closed*, queda auditada en PostgreSQL y **bloquea el merge** en GitHub hasta corregir los hallazgos críticos/altos y contar con **aprobación manual humana**.

---

## Mapa de entregables y documentación

| Entregable | Ubicación en el repositorio |
| --- | --- |
| **Specs — Outcome e indicadores** | [specs/outcome.md](specs/outcome.md) |
| **Specs — Arquitectura (original vs. final)** | [specs/architecture.md](specs/architecture.md) |
| **Specs — Reglas de negocio y seguridad** | [specs/business-rules.md](specs/business-rules.md) |
| **Specs — Contratos API y MCP** | [specs/api.md](specs/api.md) |
| **Specs — Criterios de aceptación** | [specs/acceptance-criteria.md](specs/acceptance-criteria.md) |
| **Modelo de datos (ER SQLite + PostgreSQL)** | [specs/data-model.md](specs/data-model.md) |
| **AI Development Log** | [specs/ai-log.md](specs/ai-log.md) |
| **Diagrama arquitectura original (`.drawio`)** | [docs/diagrams/arquitectura_original.drawio](docs/diagrams/arquitectura_original.drawio) |
| **Diagrama arquitectura final (`.drawio`)** | [docs/diagrams/arquitectura_final.drawio](docs/diagrams/arquitectura_final.drawio) |
| **Historial de cambios** | [CHANGELOG.md](CHANGELOG.md) |
| **Guía de despliegue DevSecOps** | [docs/DEVSECOPS_SETUP.md](docs/DEVSECOPS_SETUP.md) |
| **Guía de presentación y defensa (5 láminas / 4 min)** | [docs/PRESENTACION_5_LAMINAS.md](docs/PRESENTACION_5_LAMINAS.md) |
| **Presentación final (5 láminas 16:9: HTML interactivo, PDF y PPTX)** | [index.html](docs/presentation/index.html) (Modo Presentador `P`) · [PDF](docs/presentation/Presentacion_Final_DevSecOps_PRs.pdf) · [PPTX](docs/presentation/Presentacion_Final_DevSecOps_PRs.pptx) |
| **Plan de escenarios de PR** | [docs/PR_SCENARIOS.md](docs/PR_SCENARIOS.md) y [vulnerabilities/manifest.json](vulnerabilities/manifest.json) |
| **Skills de los 3 agentes** | [skills/secure-code-review/SKILL.md](skills/secure-code-review/SKILL.md), [skills/secrets-and-deps/SKILL.md](skills/secrets-and-deps/SKILL.md), [skills/fix-proposal/SKILL.md](skills/fix-proposal/SKILL.md) |
| **Workflows de n8n** | [pr-security-review.n8n.json](devsecops/workflows/pr-security-review.n8n.json) y [owasp-rag-ingest.n8n.json](devsecops/workflows/owasp-rag-ingest.n8n.json) |
| **Quality Gate (GitHub Actions)** | [.github/workflows/security-quality-gate.yml](.github/workflows/security-quality-gate.yml) y [evaluate_gate.py](devsecops/scripts/evaluate_gate.py) |
| **Template empresarial de PR y Comentario** | [.github/pull_request_template.md](.github/pull_request_template.md), [.github/CODEOWNERS](.github/CODEOWNERS) y [pr_review_comment.md](devsecops/templates/pr_review_comment.md) |
| **Base RAG OWASP y SQL** | [devsecops/rag/owasp/](devsecops/rag/owasp/) y [devsecops/db/init.sql](devsecops/db/init.sql) |
| **Pruebas unitarias** | [tests/test_smoke.py](tests/test_smoke.py), [tests/test_catalog_media.py](tests/test_catalog_media.py), [tests/test_evaluate_gate.py](tests/test_evaluate_gate.py) |

---

## Resultados verificados en vivo (5 Pull Requests reales)

| PR | Escenario | Escáneres (crudo) | Hallazgos IA | Decisión Gate | Duración n8n |
| :---: | :--- | :---: | :---: | :--- | :---: |
| **#1** | `test/sql-injection` (OWASP A03) | 2 | 1 (`CRITICAL`) | `BLOCK` | `39.96 s` |
| **#11** | `test/exposed-secret` (Gitleaks + A02) | 1 | 3 (`2C / 1H`, redactado) | `BLOCK` | `50.26 s` |
| **#12** | `test/vulnerable-dependency` (`requests==2.31.0`, 3 CVEs) | 3 | 4 (`3H / 1M`) | `BLOCK` | `57.77 s` |
| **#13** | `test/idor` (OWASP A01 — detección semántica pura) | **0** | **1 (`HIGH`)** | `BLOCK` | `26.48 s` |
| **#2** | `test/safe-query` (ORM seguro — control negativo) | 0 | 0 (`0` FP) | `PASS_WITH_MANUAL_APPROVAL` | `16.43 s` |

---

## Convención de trazabilidad Humano vs. Agente

- **Issues y Pull Requests:** etiquetados con `author:human`, `author:agent` o `author:human+agent`.
- **Commits:** prefijo explícito (`[Human]`, `[Agent]`, `[Human+Agent]`) y trailer `Co-authored-by:` cuando participa un agente de IA. Ver detalle completo en [specs/ai-log.md](specs/ai-log.md).

---

## Puesta en marcha rápida

### 1. Stack DevSecOps (n8n + PostgreSQL `pgvector` + Cloudflare Quick Tunnel)

```powershell
Copy-Item .env.devsecops.example .env.devsecops
docker compose --env-file .env.devsecops -f docker-compose.devsecops.yml up -d
.\devsecops\scripts\sync_tunnel_url.ps1
```

Consulta los pasos detallados de credenciales, importación de workflows e indexación RAG en [docs/DEVSECOPS_SETUP.md](docs/DEVSECOPS_SETUP.md).

Consultar métricas de auditoría en PostgreSQL:

```powershell
docker compose --env-file .env.devsecops -f docker-compose.devsecops.yml exec postgres psql -U devsecops -d devsecops -c "SELECT * FROM v_pr_review_metrics;"
```

### 2. Aplicación base `VulnStore` (Docker o local)

**Con Docker:**
```powershell
Copy-Item .env.example .env
docker compose up --build -d
```
Disponible en `http://127.0.0.1:5000`.

**Ejecución local sin Docker (Windows PowerShell):**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
flask --app run.py init-db
flask --app run.py seed-demo
flask --app run.py run --debug
```

**Cuentas de ejemplo (`SEED_DEMO=true`):**
| Rol | Correo | Contraseña |
| --- | --- | --- |
| Administrador | `admin@vulnstore.local` | `AdminDemo123!` |
| Cliente | `cliente@vulnstore.local` | `ClienteDemo123!` |

### 3. Ejecución de pruebas unitarias

```powershell
# Con Docker
docker compose --profile test run --rm --build tests

# Local (con .venv activado)
python -m pytest -q
```
