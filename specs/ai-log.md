# AI Development Log (`ai-log.md`)

**Proyecto:** Revisión Automatizada de Seguridad en Pull Requests mediante Agentes de IA (`VulnStore`)  
**Estudiante / Director:** Christian Valdespino (`8-1014-2353`, `@Chrisvlj`)  
**Curso:** Tópicos Especiales II — U.T.P. F.I.S.C. (`1GS-241 II 2026`) — Prof. Regis Rivera

---

## 1. Modelo de trabajo: Director Humano + Multiagentes

Siguiendo la guía del curso (*"Usted es el jefe / director del proyecto, los agentes apoyan en diferentes aspectos"*), la participación se divide en dos capas claras:

### A. Participación en el desarrollo del proyecto
- **Director del proyecto (Humano — Christian Valdespino, `@Chrisvlj`):**
  - Definió el problema, alcance (sin pentesting ni despliegue), arquitectura de alto nivel inicial (`arquitectura_original.drawio`) y los escenarios de evaluación (`docs/PR_SCENARIOS.md`).
  - Seleccionó las decisiones de arquitectura (LLM en la nube con modelos gratuitos de OpenRouter, escáneres en GitHub Actions Ubuntu, PostgreSQL + `pgvector` en Docker Desktop).
  - Gestionó las cuentas, tokens mínimos (OpenRouter API Key, GitHub Fine-Grained PAT), configuración de credenciales en n8n y publicación de workflows.
  - Dirigió iteraciones de calidad y UX: solicitó eliminar la numeración `1`/`2` entre flujo principal y flujo auxiliar RAG, reorganizar el lienzo de n8n por etapas, adoptar un template empresarial de PR, eliminar emojis/relleno del comentario automatizado y refinar la presentación de 5 láminas bajo el sistema tipográfico **Swiss International (`ikb`)** de `guizang-ppt-skill` conservando la simetría visual de 6 carriles entre el diagrama original y el final.
  - Validó cada entregable contra la rúbrica del curso.
- **Agente asistente de ingeniería (IA — Antigravity):**
  - Auditó el entorno local Windows (Docker Desktop, Python, Git, `gh` CLI).
  - Implementó la infraestructura Docker (`docker-compose.devsecops.yml`, `devsecops/db/init.sql`), el workflow de GitHub Actions (`security-quality-gate.yml`), el orquestador/validador (`evaluate_gate.py`), los 3 `SKILL.md`, las 5 guías OWASP para RAG, los 2 workflows `.n8n.json`, pruebas unitarias y la carpeta `specs/`.
  - Ejecutó diagnósticos en vivo sobre logs de GitHub Actions, n8n y PostgreSQL para resolver fallos de integración.

### B. Multiagentes en tiempo de ejecución (n8n)
| Agente | Skill (`SKILL.md`) | Herramientas | Rol |
| --- | --- | --- | --- |
| **Agente de Vulnerabilidades OWASP** | `skills/secure-code-review/SKILL.md` | RAG `pgvector` + GitHub Remote MCP + LLM OpenRouter | Analiza Semgrep + diff, detecta fallas OWASP y filtra falsos positivos |
| **Agente de Secretos y Dependencias** | `skills/secrets-and-deps/SKILL.md` | RAG `pgvector` + GitHub Remote MCP + LLM OpenRouter | Evalúa Gitleaks y `pip-audit`, explica impacto y valida configuración segura |
| **Agente de Remediación** | `skills/fix-proposal/SKILL.md` | RAG `pgvector` + LLM OpenRouter | Consolida hallazgos y propone correcciones de código en JSON estricto |

---

## 2. Convención de autoría identificable (Humano vs. Agente)

Para mantener transparencia total en un repositorio individual:
- **Etiquetas en GitHub Issues y PRs:**
  - `author:human` — tareas, decisiones o validación realizadas directamente por el estudiante.
  - `author:agent` — código, automatización o pruebas generadas por el agente bajo dirección humana.
  - `author:human+agent` — trabajo co-diseñado (arquitectura, specs, revisión conjunta).
- **Commits identificables:**
  - Prefijo explícito `[Human]`, `[Agent]` o `[Human+Agent]` en el mensaje del commit.
  - Trailer estándar `Co-authored-by: Antigravity AI Agent <agent@vulnstore.local>` cuando interviene el agente.

### Trazabilidad de commits históricos previos a la convención de prefijo

| Commit | Descripción | Autoría real |
| --- | --- | --- |
| `7d4d4e6` | `Initial commit` (app base VulnStore y plan de escenarios) | Humano (línea base de laboratorio) |
| `dddf9a9` | `docs: reescribir README con guias de ejecucion y pruebas` | Humano |
| `da09b00` | `feat(devsecops): agregar workflows n8n, quality gate, skills y RAG OWASP` | Humano (dirección/decisiones) + Agente (implementación) |
| `f3563cf` | `chore(devsecops): checkout SHA-256, Semgrep diff-aware, pytest>=9.0.3 y template empresarial de PR` | Humano (dirección) + Agente (diagnóstico/implementación) |
| `0a3de98` | `fix(n8n): priorizar JSON.parse directo antes de strip de bloques markdown` | Humano + Agente (diagnóstico sobre `pr_review_runs`) |
| `edb8fea` | `feat(devsecops): formato empresarial sin emojis para el comentario de revision en PRs` | Humano (criterio UX/empresarial) + Agente (implementación) |

---

## 3. Retos técnicos reales encontrados y resueltos

| # | Problema detectado en pruebas reales | Causa raíz | Solución aplicada |
| --- | --- | --- | --- |
| 1 | **Fallo de `actions/checkout@v4` en GitHub Actions (`exit code 128`)** | El repositorio `Chrisvlj/TOPICOS` usa formato **Git SHA-256** (hashes de 64 caracteres), mientras `actions/checkout@v4` inicializa SHA-1 por defecto. | Reemplazo por `git clone` nativo compatible con SHA-256 usando `GITHUB_TOKEN` (y borrado inmediato del token en `.git/config`). |
| 2 | **Exposición de n8n local sin dominio propio** | Cloudflare Zero Trust Named Tunnel exige un dominio DNS propio. | Integración de **Cloudflare Quick Tunnel** (`cloudflare/cloudflared:latest`, `*.trycloudflare.com`, \$0) en `docker-compose.devsecops.yml` + script `sync_tunnel_url.ps1` para sincronizar GitHub Secrets automáticamente. |
| 3 | **`ReferenceError: process is not defined` en webhook de n8n** | El *JS Task Runner* de **n8n v3.5.8** no expone `process.env` ni `Buffer` por defecto en nodos Code. | Migración a `$env.*` y comparación de secreto en tiempo constante en JavaScript puro (`safeEqual`). |
| 4 | **`HTTP 429` y timeout `HTTP 524` (>100 s en Cloudflare) con modelos gratuitos** | `google/gemma-4-31b-it:free` tenía saturación temporal y `nemotron-3-ultra-550b` excedía los 100 s del proxy de Cloudflare. | Cambio a ejecución secuencial con 3 reintentos (`5 s`), embeddings gratuitos `nvidia/nemotron-3.5-embed-1b:free` (2048d) y modelo rápido `nvidia/nemotron-3.5-lightning:free` (latencia bajó a **`16.43 s` – `27.40 s`**). Se documentó además Google AI Studio gratuito como respaldo de 1,500 req/día. |
| 5 | **Ruido de Semgrep y CVE base en `pytest==8.4.2`** | Semgrep escaneaba archivos no tocados por el PR (13 alertas) y `pip-audit` detectó `CVE-2025-71176` en `pytest==8.4.2`. | Semgrep *diff-aware* limitado a archivos modificados en el PR + actualización de `pytest>=9.0.3,<10.0` + deduplicación en `normalize_pip_audit()`. Resultado: **0 hallazgos** en PR seguro (`test/safe-query`) y **2 alertas exactas** en `test/sql-injection`. |
| 6 | **Falso error de schema JSON por bloques ```` ```python ```` internos** | El Agente 3 devolvió JSON 100 % válido, pero el regex de limpieza capturaba el bloque ```` ```python ```` dentro de `suggested_fix`. | Priorización de `JSON.parse(raw)` directo antes de recortar fences externos (`^```...```$`). La política *fail-closed* demostró su valor manteniendo bloqueado el PR mientras se corregía. |

---

## 4. Lecciones aprendidas
- **Los escáneres deterministas y la IA se complementan:** los escáneres aportan evidencia verificable sin alucinaciones; los agentes con RAG OWASP traducen hallazgos en explicaciones claras y remediaciones contextualizadas a Flask/SQLAlchemy/Jinja2.
- **El principio *fail-closed* es esencial:** ante límites de cuota (`429`) o errores de parseo, el sistema bloquea preventivamente y preserva la evidencia determinista, logrando **0 PRs vulnerables integrados sin aprobación**.
- **Supervisión humana activa:** las decisiones de arquitectura, diseño visual del flujo en n8n, calidad de plantillas empresariales y aprobación final del PR siempre requirieron criterio humano.
