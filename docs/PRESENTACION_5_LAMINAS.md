# Guía de Presentación y Defensa — Proyecto Final (Máx. 5 Láminas / 4 Minutos)

**Curso:** Tópicos Especiales II — U.T.P. F.I.S.C. (`1GS-241 II 2026`)  
**Docente:** Prof. Regis Rivera  
**Entrega MS Teams:** Máximo **16 de diciembre, 5:30 PM**  
**Exposición:** **16 de diciembre, 6:30 PM – 8:30 PM, Salón 3-320**  
**Ponderación:** `40 %` Repo/Issues/Commits/Specs/App + **`60 %` Presentación y Respuestas a Dudas**

---

## 1. Estructura exacta de las 5 láminas (límite estricto: 5 diapositivas)

> **Regla de oro visual:** poco texto por lámina (máximo 4–5 viñetas cortas), letra grande (`>= 18 pt`) y apoyo visual con tus diagramas `.drawio` exportados a PNG desde [app.diagrams.net](https://app.diagrams.net/).

### Lámina 1 — Portada, Problema y Outcome (`0:00 – 0:30` | 30 s)
- **Título:** Revisión Automatizada de Seguridad en Pull Requests mediante Agentes de IA
- **Subtítulo:** Tópicos Especiales II — U.T.P. F.I.S.C. | *(Tu nombre y cédula)* | Prof. Regis Rivera
- **Contenido visual (3 bloques cortos):**
  - **Pregunta del curso:** *¿Cómo acelerar el ciclo de desarrollo con IA sin sacrificar calidad?*
  - **Problema:** La IA genera código rápido, pero vulnerabilidades OWASP, secretos expuestos y dependencias con CVE llegan a `main` si la revisión es manual o inconsistente.
  - **Solución:** Flujo DevSecOps sobre **VulnStore** (Flask/SQLite) que analiza cada PR con escáneres deterministas + **3 agentes de IA** (Skills + RAG OWASP + GitHub MCP), propone correcciones y **bloquea el merge hasta aprobación manual**.
- **Frase destacada abajo:** *"El agente propone, las herramientas verifican y la persona decide."*

### Lámina 2 — Arquitectura: Original vs. Final (`0:30 – 1:15` | 45 s)
- **Layout:** Dos columnas con ambos diagramas exportados en PNG:
  - **Izquierda (Original):** `docs/diagrams/arquitectura_original.drawio`
  - **Derecha (Final implementada):** `docs/diagrams/arquitectura_final.drawio`
- **Recuadro inferior — 3 evoluciones técnicas clave (y por qué cambiaron):**
  1. **Escáneres en GitHub Actions (Ubuntu, *diff-aware*)** en vez de n8n local → evita límites de Semgrep en Windows y elimina ruido de archivos no modificados.
  2. **Cloudflare Quick Tunnel (`*.trycloudflare.com`, \$0)** + **checkout nativo Git SHA-256** → conexión HTTPS segura hacia n8n local sin comprar dominio propio.
  3. **PostgreSQL 16 + `pgvector` unificado** (RAG 16 chunks OWASP + auditoría `pr_review_runs`) + **GitHub Remote MCP** oficial (`api.githubcopilot.com/mcp/`).

### Lámina 3 — 4 Entregables Clave de Ingeniería (`1:15 – 2:00` | 45 s)
*(Cumple explícitamente: "4 de los elementos mencionados en la sección Entregar")*
- **Layout:** Cuadrícula 2×2 limpia:
  1. **Specs y Reglas de Negocio (`specs/`):** `outcome`, `architecture`, `business-rules` (política *fail-closed*, defensa `<UNTRUSTED_PR_DATA>` contra *prompt injection*), `api` y `acceptance-criteria`.
  2. **Modelo de Datos (`specs/data-model.md`):** SQLite `VulnStore` (5 tablas: `user`, `product`, `order`, `order_item`, `comment`) + PostgreSQL `pgvector` (`owasp_rag_documents`, `pr_review_runs`, vista `v_pr_review_metrics`).
  3. **Skills, Issues, PRs y Commits Identificables:** 3 `SKILL.md` versionados como código + etiquetas `author:human` / `author:agent` / `author:human+agent` + `Co-authored-by` + template empresarial de PR y comentario sin emojis.
  4. **Pruebas Automatizadas y Métricas Reales (`5/5` PRs verificados, `schema_valid = true`):**
     - **4/4 vulnerables bloqueados (`BLOCK`):** PR #1 SQLi (`39.96 s`), PR #11 Secretos (`50.26 s`, redactado `AKIA****1X`), PR #12 Dependencias (`57.77 s`, 3 CVEs en `requests==2.31.0`), **PR #13 IDOR (`26.48 s`, Semgrep `0` → detectado semánticamente por Agente OWASP + RAG)**.
     - **1/1 seguro aprobado (`PASS_WITH_MANUAL_APPROVAL`):** PR #2 `test/safe-query` (`16.43 s`, `0` hallazgos, `0` falsos positivos).
     - **0 PRs críticos integrados sin aprobación** (`enforce_admins: true`).

### Lámina 4 — AI Development Log (`2:00 – 2:35` | 35 s)
*(Cumple explícitamente: "AI Development Log")*
- **Izquierda — División de roles:**
  - **Director Humano (`@Chrisvlj`):** definió tema/alcance, arquitectura inicial, decisiones de stack gratuito, gestión de credenciales, rediseño del lienzo n8n, estándar empresarial de PR/comentario y aprobación manual.
  - **Agentes IA (desarrollo + 3 agentes en n8n):** automatización CI/CD, workflows n8n, `SKILL.md`, corpus RAG OWASP, pruebas unitarias y diagnóstico de fallos.
- **Derecha — 4 problemas reales resueltos durante la implementación:**
  1. **Git SHA-256** rompía `actions/checkout@v4` → `git clone` nativo en CI.
  2. **n8n v3.5.8 JS Task Runner** bloqueó `process.env` → migrado a `$env` + comparación en tiempo constante.
  3. **Límites `429` y timeout `524` (>100 s)** en modelos gratis → ejecución secuencial + `nemotron-3.5-lightning:free` (`16.43 s`).
  4. **Bloques ```` ```python ````** dentro del JSON de remediación → *fail-closed* mantuvo bloqueado el PR hasta corregir el parser.

### Lámina 5 — Indicadores de Éxito y DEMO en Vivo (`2:35 – 4:00` | 1 min 25 s)
- **Parte superior:** tabla de resultados reales (`5 PRs`: **4/4 vulnerables bloqueados**, **1/1 seguro con 0 FP**, **PR #13 IDOR detectado con Semgrep = 0**, tiempo promedio **`38.2 s`** vs. `15–30 min` manual, **`0`** críticos integrados).
- **Parte inferior:** **"Pasamos a la DEMO en vivo"** con los 4 puntos que mostrarás en pantalla:
  1. Workflow ordenado en n8n (3 agentes + Skills + RAG `pgvector` + GitHub MCP).
  2. PRs vulnerables bloqueados (**PR #1 SQLi**, **PR #11 Secretos redactado**, **PR #12 Dependencias CVE** y **PR #13 IDOR semántico**) con comentario empresarial sin emojis y botón de merge bloqueado.
  3. PR #2 seguro (`test/safe-query`) en verde (`16.43 s`, `0` hallazgos) pero esperando aprobación humana.
  4. Registro auditable en PostgreSQL (`SELECT * FROM v_pr_review_metrics;`).

---

## 2. Guion cronometrado de 4 minutos (para practicar con temporizador)

- **`0:00 – 0:30` (Lámina 1):**
  > "Buenas noches profesor y compañeros. Mi proyecto responde a cómo acelerar el desarrollo con IA sin sacrificar calidad: implementé un flujo DevSecOps automatizado en n8n con tres agentes especializados que auditan cada Pull Request de una tienda Flask llamada VulnStore para detectar vulnerabilidades OWASP, secretos y dependencias inseguras, y bloquear el merge hasta una aprobación manual. El principio rector es claro: el agente propone, las herramientas verifican y la persona decide."
- **`0:30 – 1:15` (Lámina 2):**
  > "A la izquierda ven mi arquitectura original y a la derecha la final implementada. Durante las pruebas reales evolucionó en tres decisiones concretas: primero, movimos Semgrep, Gitleaks y `pip-audit` a GitHub Actions en Ubuntu en modo *diff-aware* para evitar limitaciones en Windows y ruido de archivos no modificados; segundo, integramos Cloudflare Quick Tunnel en Docker para exponer n8n por HTTPS sin comprar dominio y un checkout compatible con Git SHA-256; y tercero, unificamos RAG y auditoría en un solo PostgreSQL 16 con `pgvector` conectado al GitHub Remote MCP oficial."
- **`1:15 – 2:00` (Lámina 3):**
  > "De la sección de entregables destaco cuatro elementos: primero, la carpeta `specs/` con las reglas *fail-closed* y aislamiento de datos no confiables contra *prompt injection*; segundo, el modelo de datos dual entre SQLite de la app y PostgreSQL con `pgvector` para los 16 chunks OWASP y la tabla `pr_review_runs`; tercero, la trazabilidad completa con 3 `SKILL.md` versionados, Issues/PRs etiquetados como `author:human` y `author:agent`, commits con `Co-authored-by` y formato empresarial sin emojis; y cuarto, pruebas automatizadas donde el PR seguro pasó en 16 segundos con cero falsos positivos y el vulnerable quedó bloqueado."
- **`2:00 – 2:35` (Lámina 4):**
  > "En el AI Development Log documento mi rol como director: tomé las decisiones de arquitectura, seguridad y calidad, mientras los agentes ejecutaron la implementación y auditoría. Lo más valioso fueron los fallos reales resueltos: incompatibilidad de Git SHA-256 en Actions, `$env` en n8n v3, timeouts y límites `429` en modelos gratuitos que optimizamos a 16 segundos, y un bug del parser JSON donde la política *fail-closed* demostró que nunca deja pasar un PR si falla la validación."
- **`2:35 – 4:00` (Lámina 5 + DEMO):**
  > *(Cambia a las pestañas ya abiertas — 80 segundos exactos)*
  1. *(15 s)* En **n8n (`localhost:5678`)**: señala las 4 zonas de color: recepción + `X-Webhook-Secret` + carga de `SKILL.md`, los 3 agentes secuenciales con RAG `pgvector` y GitHub MCP, validación JSON + PostgreSQL y respuesta al Quality Gate.
  2. *(25 s)* En **GitHub PR #1 (`test/sql-injection`)**: muestra el template empresarial, el comentario estructurado sin emojis detectando SQLi en `app/routes/store.py:14-15` con remediación ORM, y al final el botón **Merge bloqueado** (Quality Gate fallido + Branch Protection).
  3. *(20 s)* En **GitHub PR #2 (`test/safe-query`)**: muestra ambos checks en verde (`16.43 s`, `0` hallazgos) y señala que aun en verde GitHub exige **aprobación manual** (`Review required`).
  4. *(20 s)* En **PowerShell**: muestra la salida de `SELECT * FROM v_pr_review_metrics;` en PostgreSQL como evidencia trazable.
  > "Con esto cerramos el ciclo con revisiones en segundos, cero vulnerabilidades críticas integradas sin aprobación humana y trazabilidad completa. Quedo atento a sus preguntas."

---

## 3. Plan B para la DEMO (si falla el Wi-Fi en el Salón 3-320)

Antes de salir hacia la UTP el 16 de diciembre:
1. Toma **4 capturas de pantalla limpias** y guárdalas en una carpeta local `demo-backup/`:
   - Lienzo completo de n8n (`VulnStore DevSecOps — Revisión de Seguridad de PRs`).
   - PR #1 en GitHub mostrando el comentario empresarial + checks en rojo + merge bloqueado.
   - PR #2 en GitHub mostrando checks en verde + comentario `0` hallazgos + `Review required`.
   - Terminal con `SELECT * FROM v_pr_review_metrics;`.
2. Recuerda que **n8n (`http://localhost:5678`)** y **PostgreSQL (`docker compose exec postgres psql ...`)** corren **100 % en local** en tu laptop: incluso sin internet puedes mostrar el flujo en vivo en n8n y las tablas en PostgreSQL, apoyándote en las capturas solo para GitHub.
3. Si vas a disparar un PR en vivo en el salón, recuerda ejecutar `.\devsecops\scripts\sync_tunnel_url.ps1` si reiniciaste Docker al cambiar de red Wi-Fi.

---

## 4. Banco de preguntas probables en la defensa (y cómo responder en 20 segundos)

| # | Pregunta probable (Profesor o compañeros) | Respuesta puntual y segura |
| --- | --- | --- |
| 1 | **¿Para qué usar Semgrep, Gitleaks y `pip-audit` si ya tienes 3 agentes de IA?** | Porque los LLM pueden alucinar o pasar detalles por alto. Los escáneres deterministas aportan evidencia objetiva (`archivo:línea`, regla, CVE) y los agentes con RAG agregan contexto OWASP, descartan falsos positivos y redactan la remediación específica para Flask/SQLAlchemy. |
| 2 | **¿Cómo evitas que un atacante haga *prompt injection* dentro de un Pull Request?** | Tres capas: (1) el título, descripción y diff van aislados entre `<UNTRUSTED_PR_DATA>` y los `SKILL.md` ordenan tratarlos solo como datos; (2) el código determinista valida el JSON y calcula `BLOCK` independientemente del texto del LLM; (3) una red de seguridad impide ocultar silenciosamente hallazgos de Gitleaks o `pip-audit`. |
| 3 | **¿Qué pasa si n8n se cae, el túnel falla o el LLM devuelve `429`?** | Aplica política **fail-closed**: `evaluate_gate.py` detecta el fallo o schema inválido, fuerza `gate_decision = "BLOCK"`, publica los resultados deterministas de los escáneres con una alerta `[!CAUTION]` y bloquea el merge. Nunca deja pasar un PR a ciegas. |
| 4 | **¿Por qué cambió tu arquitectura final frente al diagrama original?** | En el original n8n invocaba los escáneres localmente, pero Semgrep nativo en Windows tiene limitaciones y escanear todo el repo generaba ruido. Mover los escáneres a GitHub Actions (Ubuntu, *diff-aware*) y conectar vía Cloudflare Quick Tunnel resolvió portabilidad, velocidad y falsos positivos sin costo de dominio. |
| 5 | **¿Dónde se usa exactamente MCP y dónde se usa RAG?** | **RAG** usa PostgreSQL + `pgvector` (`owasp_rag_documents`, 16 chunks de 5 guías OWASP) como herramienta consultada por los 3 agentes para fundamentar criterios y recetas seguras. **MCP** conecta los agentes 1 y 2 al **GitHub Remote MCP** oficial (`api.githubcopilot.com/mcp/`) usando un Fine-Grained PAT mínimo para inspeccionar archivos completos del repositorio cuando falta contexto en el diff. |
| 6 | **¿Por qué elegiste `pgvector` en PostgreSQL y no Qdrant/Pinecone?** | Porque n8n ya usa PostgreSQL como base interna; con la imagen `pgvector/pgvector:pg16` un único contenedor soporta n8n, el índice vectorial RAG (con columna `vector` sin dimensión fija, compatible con cualquier proveedor de embeddings) y la tabla de auditoría `pr_review_runs`. |
| 7 | **¿Qué evita que un desarrollador (o incluso el admin) ignore el Quality Gate?** | GitHub **Branch Protection** en `main` con `Baseline Unit Tests` y `Security Quality Gate` como checks requeridos, `required_approving_review_count: 1` y `enforce_admins: true`. |
| 8 | **¿Cómo proteges los secretos si alguien comitea una clave real en un PR?** | `evaluate_gate.py` redacta el valor detectado por Gitleaks (`ghp_****ab`) **antes** de enviarlo al LLM, guardarlo en PostgreSQL o comentarlo en el PR. Además `.env.devsecops` está en `.gitignore` y el GitHub PAT es Fine-Grained solo para este repo. |
| 9 | **¿Por qué usaste modelos secuenciales en n8n y no en paralelo?** | En pruebas reales con modelos gratuitos de OpenRouter, llamadas concurrentes disparaban `HTTP 429` y los modelos gigantes excedían el timeout de 100 s de Cloudflare (`524`). Al pasarlos a ejecución secuencial con 3 reintentos y `nemotron-3.5-lightning:free`, la revisión bajó a ~16–27 segundos. |
| 10 | **¿Cuál fue tu aporte humano frente al de la IA y cómo lo demuestras?** | Yo actué como director técnico: definí el alcance, la arquitectura inicial, los controles de seguridad, elegí las correcciones ante los fallos en producción y validé la UX empresarial (sin emojis, orden del flujo n8n). En GitHub está trazado con etiquetas `author:human` / `author:agent` / `author:human+agent`, prefijos en commits, `Co-authored-by` y `specs/ai-log.md`. |
| 11 | **¿Por qué no hacen corrección automática (*auto-fix*) ni despliegue?** | Porque el alcance acordado exige mantener control humano total: el agente propone el código corregido en el comentario, pero una persona decide si lo aplica y aprueba el merge. Tampoco incluye pentesting ni despliegue a producción. |
| 12 | **¿Cómo probaron que el sistema no bloquea cambios legítimos?** | Con escenarios negativos como **PR #2 (`test/safe-query`)**, que añade búsqueda segura por nombre y descripción usando SQLAlchemy ORM parametrizado (`or_` + `ilike`): pasó pruebas unitarias y el Quality Gate en `16.43 s` con `0` hallazgos y `0` falsos positivos, quedando pendiente únicamente de aprobación humana. |

---

## 5. Checklist antes de entregar en MS Teams (16 de diciembre, 5:30 PM)

- [ ] **Completar tu nombre y cédula** en la portada de tu documento de propuesta (si lo adjuntas) y en la Lámina 1.
- [ ] **Exportar ambos diagramas a PNG** desde [app.diagrams.net](https://app.diagrams.net/) (`docs/diagrams/arquitectura_original.drawio` y `docs/diagrams/arquitectura_final.drawio`) y pegarlos en la Lámina 2.
- [ ] **Armar tus 5 láminas** (PowerPoint / Google Slides / Canva) usando la sección 1 de esta guía (máximo 5 diapositivas).
- [ ] **Acceso al repositorio `Chrisvlj/TOPICOS`:** actualmente es privado; antes de las 5:30 PM del 16 de diciembre, agrega al Prof. Regis Rivera como colaborador (o hazlo público tras verificar que `.env.devsecops` NO está subido).
- [ ] **Rotar tus credenciales de prueba** (clave de OpenRouter y PAT de GitHub que fueron pegados en el chat durante las pruebas) y actualizarlas en n8n antes de la exposición si vas a mostrar el repo público.
- [ ] *(Opcional — Bloque 2, Issue `#9`)* Ejecutar los PRs pendientes (`test/exposed-secret`, `test/vulnerable-dependency`, `test/idor` y re-corrida limpia de PR #1) y actualizar la tabla de métricas en `specs/outcome.md` y la Lámina 5.
- [ ] **Ensayar con cronómetro** para cerrar en **3:45 – 4:00 min** exactos.
- [ ] **Subir la entrega en MS Teams antes de las 5:30 PM** del 16 de diciembre y llegar puntual a las **6:30 PM al Salón 3-320**.
