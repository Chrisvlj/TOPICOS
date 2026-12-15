# Historial de Cambios (CHANGELOG)

Todos los cambios relevantes de este proyecto se documentan siguiendo el formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [0.7.1] - 2026-12-15
### Seguridad y Trazabilidad
- **Endurecimiento *fail-closed* del webhook en n8n (`devsecops/workflows/pr-security-review.n8n.json`):** el nodo `Autenticar y Cargar Skills` ahora exige `Boolean(expectedSecret) && safeEqual(expectedSecret, receivedSecret)`, rechazando con `HTTP 401` si `DEVSECOPS_WEBHOOK_SECRET` no está configurado.
- **Sanitización contra *prompt injection* en n8n:** agregada `sanitizeUntrusted()` para neutralizar cualquier etiqueta `<UNTRUSTED_PR_DATA>` o `</UNTRUSTED_PR_DATA>` (case-insensitive) en `title`, `changed_files`, `diff`, `requirements_txt` y el payload serializado antes de construir los prompts de los Agentes 1 y 2.
- **Trazabilidad de costo por ejecución (`estimated_cost_usd`):** registrada en `validated_report.metrics.estimated_cost_usd` (`$0.00` en modelos `:free` o valor configurable vía `DEVSECOPS_ESTIMATED_COST_USD`), documentada en `devsecops/schemas/review_output.schema.json`, validada en `devsecops/scripts/evaluate_gate.py` (con prueba unitaria en `tests/test_evaluate_gate.py`) y proyectada en `v_pr_review_metrics` (`devsecops/db/init.sql`) sin alterar columnas de `pr_review_runs`.
- **Especificaciones actualizadas (`specs/data-model.md`, `specs/business-rules.md`, `specs/api.md`):** documentados el endurecimiento *fail-closed*, la sanitización de delimitadores, la trazabilidad de costo y la separación por principio de privilegio mínimo entre GitHub Remote MCP (solo lectura contextual en Agentes 1 y 2) y la publicación de comentarios en PRs desde GitHub Actions (`actions/github-script`).

### Corregido
- Ocultos controles interactivos (`#hint`, `#nav`, overlays) en `@media print` dentro de `docs/presentation/index.html` y regenerado `docs/presentation/Presentacion_Final_DevSecOps_PRs.pdf` con 5 páginas `16:9` limpias sin elementos de UI del navegador.
- Sincronizado `docs/PRESENTACION_5_LAMINAS.md` con el contenido definitivo v0.7.0 (autor `Christian Valdespino · 8-1014-2353`, 3 tarjetas en Lámina 4, 3 bloques + KPIs en Lámina 5, PR `#1` y PR `#13` como ejemplos principales en formato empresarial y recordatorio de Docker Desktop + `sync_tunnel_url.ps1`).
- Corregidos los cuerpos Markdown de los Issues `#3`–`#9` (secuencias escapadas por PowerShell), la cuenta de pruebas en la descripción de PR `#14` (`19 pruebas unitarias`) y sincronizado `origin/main` tras el merge de PR `#14` (cierre automático de Issue `#10`) preservando Branch Protection.

## [0.7.0] - 2026-12-15
### Agregado
- Presentación final oficial de **5 láminas `16:9`** en estilo **Swiss International (`ikb` `#002FA7`)** construida con `guizang-ppt-skill` y consolidada en `docs/presentation/`:
  - `docs/presentation/index.html` (con Modo Presentador `P`, notas cronometradas de `3.6 min`, índice `ESC`, modo estático `B` y `assets/motion.min.js` offline).
  - `docs/presentation/Presentacion_Final_DevSecOps_PRs.pdf` (5 páginas exactas) y `docs/presentation/Presentacion_Final_DevSecOps_PRs.pptx` (con notas del orador).
  - Diagramas de alta resolución `docs/presentation/images/02-arch-original.png` y `02-arch-final.png` conservando el mismo diseño de 6 carriles del diagrama original enviado al docente.

### Cambiado
- Sincronizado `docs/diagrams/arquitectura_final.drawio` al mismo diseño depurado de 6 carriles de la Lámina 2.
- Actualizados `README.md`, `specs/outcome.md`, `specs/ai-log.md` y `docs/PRESENTACION_5_LAMINAS.md` con datos del estudiante (`Christian Valdespino · 8-1014-2353`), tabla de resultados del benchmark y enlaces definitivos de presentación (cierre de Issue `#10`).

## [0.6.0] - 2026-12-15
### Agregado
- Benchmark completo en vivo cubriendo los 3 tipos de hallazgo + caso lógico puro + control negativo (todos con `schema_valid = true`; PR `#1`, `#11`, `#12`, `#13` y `#14` con el formato empresarial sin emojis, mientras PR `#2` conservó el comentario previo a `edb8fea` para preservar su corrida verificada de `16.43 s` en el benchmark):
  - **PR #1 (`test/sql-injection`, V01):** `BLOCK` (`39.96 s`, `CRITICAL` OWASP A03).
  - **PR #11 (`test/exposed-secret`, V05):** `BLOCK` (`50.26 s`, Gitleaks redactado `AKIA****1X` + 2ª clave detectada por Agente Secretos, OWASP A02).
  - **PR #12 (`test/vulnerable-dependency`, V06):** `BLOCK` (`57.77 s`, `pip-audit` detecta 3 CVEs en `requests==2.31.0`, OWASP A06).
  - **PR #13 (`test/idor`, V03):** `BLOCK` (`26.48 s`, Semgrep `0` → Agente OWASP + RAG detecta IDOR semántico en `app/routes/orders.py:45`, OWASP A01).
  - **PR #2 (`test/safe-query`, N01):** `PASS_WITH_MANUAL_APPROVAL` (`16.43 s`, `0` hallazgos, `0` FP; conservó el comentario previo a `edb8fea` para no sobrescribir su corrida verificada en el benchmark).
- Actualización de métricas reales en `specs/outcome.md`, `specs/acceptance-criteria.md`, `vulnerabilities/manifest.json` y `docs/PRESENTACION_5_LAMINAS.md` (cierre de Issue `#9`).

## [0.5.0] - 2026-12-14
### Agregado
- Carpeta completa de especificaciones del proyecto en `specs/`:
  - `specs/outcome.md` (problema, resultado esperado e indicadores medidos).
  - `specs/architecture.md` (comparativa arquitectura original vs. final y ADRs).
  - `specs/business-rules.md` (reglas del Quality Gate, seguridad del sistema y reglas de VulnStore).
  - `specs/api.md` (contrato del webhook n8n, GitHub Remote MCP y endpoints Flask).
  - `specs/acceptance-criteria.md` (criterios Given/When/Then verificables).
  - `specs/data-model.md` (diagramas ER de SQLite VulnStore y PostgreSQL `pgvector` DevSecOps).
  - `specs/ai-log.md` (AI Development Log completo con retos técnicos y trazabilidad Humano/Agente).
- Diagramas editables en `docs/diagrams/`: `arquitectura_original.drawio` y `arquitectura_final.drawio`.
- `CHANGELOG.md` y actualización integral de `README.md` cubriendo todo el sistema DevSecOps.
- Etiquetas de autoría (`author:human`, `author:agent`, `author:human+agent`) y backlog de Issues en GitHub.

## [0.4.0] - 2026-12-14
### Agregado
- Plantilla empresarial de Pull Requests en `.github/pull_request_template.md` y `.github/CODEOWNERS`.
- Plantilla empresarial sin emojis para el comentario automatizado de revisión (`devsecops/templates/pr_review_comment.md`) integrada en `evaluate_gate.py` y `pr-security-review.n8n.json`.
- Prueba unitaria `test_render_pr_comment_enterprise_format_without_emojis` y `test_normalize_pip_audit_deduplicates_advisories` (6 pruebas en `tests/test_evaluate_gate.py`).
- Pruebas en vivo de extremo a extremo sobre PR #1 (`test/sql-injection` → `BLOCK`) y PR #2 (`test/safe-query` → `PASS_WITH_MANUAL_APPROVAL`, `16.43 s`, `0` hallazgos).

### Cambiado
- Checkout en `.github/workflows/security-quality-gate.yml` migrado a `git clone` nativo compatible con repositorios **Git SHA-256**.
- Semgrep configurado en modo *diff-aware* (solo analiza archivos de aplicación modificados en el PR).
- Actualizado `pytest>=9.0.3,<10.0` en `requirements.txt` para corregir `CVE-2025-71176`.
- Corregido el parser JSON en `pr-security-review.n8n.json` para priorizar `JSON.parse(raw)` directo antes de buscar bloques Markdown.

## [0.3.0] - 2026-12-14
### Agregado
- Servicio `tunnel` (`cloudflare/cloudflared:latest`) en `docker-compose.devsecops.yml` para HTTPS gratuito sin dominio propio (`*.trycloudflare.com`) y script `devsecops/scripts/sync_tunnel_url.ps1`.
- Rediseño visual de ambos workflows n8n con *Sticky Notes* por etapa, títulos sin numeración `1`/`2` y sub-nodos alineados simétricamente.
- Soporte para modelos gratuitos de OpenRouter (`nvidia/nemotron-3.5-embed-1b:free` para RAG y `nvidia/nemotron-3.5-lightning:free` / `google/gemma-4-31b-it:free` para chat).

### Corregido
- Compatibilidad con el *JS Task Runner* de n8n v3.5.8 reemplazando `process.env` por `$env` en `Autenticar y Cargar Skills`.
- Activación de Branch Protection en `main` (`Baseline Unit Tests`, `Security Quality Gate`, `1` aprobación manual, `enforce_admins: true`).

## [0.2.0] - 2026-12-14
### Agregado
- Workflows de n8n (`devsecops/workflows/owasp-rag-ingest.n8n.json` y `devsecops/workflows/pr-security-review.n8n.json`).
- Skills versionados por agente en `skills/` (`secure-code-review`, `secrets-and-deps`, `fix-proposal`).
- Base de conocimiento RAG OWASP en `devsecops/rag/owasp/` (5 guías Markdown indexadas en `pgvector`).
- Esquema PostgreSQL + `pgvector` (`devsecops/db/init.sql`) con tablas `owasp_rag_documents`, `pr_review_runs` y vista `v_pr_review_metrics`.
- Quality Gate en GitHub Actions (`.github/workflows/security-quality-gate.yml`), validador `devsecops/scripts/evaluate_gate.py`, JSON Schema (`devsecops/schemas/review_output.schema.json`) y guía `docs/DEVSECOPS_SETUP.md`.

## [0.1.0] - 2026-12-14
### Agregado
- Aplicación web base `VulnStore` (Flask, SQLAlchemy, Flask-Login, Flask-WTF, SQLite, Docker/Podman).
- Pruebas base (`tests/test_smoke.py`, `tests/test_catalog_media.py`) y plan de evaluación (`docs/PR_SCENARIOS.md`, `vulnerabilities/manifest.json`).
