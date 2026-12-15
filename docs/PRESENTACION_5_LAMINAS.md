# Guía de Presentación y Defensa — Proyecto Final (Máx. 5 Láminas / 4 Minutos)

**Curso:** Tópicos Especiales II — U.T.P. F.I.S.C. (`1GS-241 II 2026`)  
**Estudiante:** Christian Valdespino (`8-1014-2353`)  
**Docente:** Prof. Regis Rivera  
**Archivos oficiales:** [index.html](presentation/index.html) (Modo Presentador `P`) · [PDF](presentation/Presentacion_Final_DevSecOps_PRs.pdf) · [PPTX](presentation/Presentacion_Final_DevSecOps_PRs.pptx)  
**Entrega MS Teams:** Máximo **16 de diciembre, 5:30 PM**  
**Exposición:** **16 de diciembre, 6:30 PM – 8:30 PM, Salón 3-320**  
**Ponderación:** `40 %` Repo/Issues/Commits/Specs/App + **`60 %` Presentación y Respuestas a Dudas**

---

## 1. Estructura exacta de las 5 láminas (límite estricto: 5 diapositivas · v0.7.0 Swiss International `ikb`)

> **Regla de oro visual:** diseño **Swiss International (`ikb` `#002FA7`)** sobrio en `16:9`, tipografía limpia sin ruido visual, diagramas vectoriales/PNG de 6 carriles sin cruces y respaldo offline en `docs/presentation/index.html`, `Presentacion_Final_DevSecOps_PRs.pdf` y `Presentacion_Final_DevSecOps_PRs.pptx`.

### Lámina 1 — Seguridad automatizada en *Pull Requests* con agentes de IA (`0:00 – 0:30` | 30 s)
- **Encabezado:** `UTP · FISC · TÓPICOS ESPECIALES II` · `DEVSECOPS · 2026 · 01 / 05`
- **Kicker:** `PROYECTO FINAL · SISTEMAS MULTIAGENTE + CI/CD`
- **Título principal (IKB `#002FA7` + campo ASCII):** *Seguridad automatizada en **Pull Requests** con agentes de IA.*
- **Mensaje central / Principio de diseño:** *Acelerando el desarrollo asistido por IA sobre **VulnStore** sin sacrificar calidad: el agente propone, las herramientas verifican y la persona decide.*
- **Metadatos:** **Christian Valdespino (`8-1014-2353`)** | **Docente:** Prof. Regis Rivera

### Lámina 2 — Evolución de la arquitectura del sistema (`0:30 – 1:15` | 45 s)
- **Encabezado:** `01 · EVOLUCIÓN ARQUITECTÓNICA` · `ORIGINAL VS. FINAL · 02 / 05`
- **Subtítulo técnico:** `ESCÁNERES A CI · TÚNEL HTTPS · PGVECTOR + MCP`
- **Comparativa visual full-width apilada (mismo diseño de 6 carriles):**
  - **Bloque `01 · DISEÑO ORIGINAL ENVIADO` (`images/02-arch-original.png`):** n8n local invocaba directamente los escáneres (`Semgrep`, `Gitleaks`, `npm/pip-audit`) en el host tras recibir el webhook de GitHub.
  - **Bloque `02 · ARQUITECTURA FINAL ACTUALIZADA` (`images/02-arch-final.png`):** pipeline híbrido *Nube + Docker local* — `1. GitHub (Branch Protection)` → `2. GitHub Actions CI (Checkout SHA-256 + pytest + Semgrep diff-aware + Gitleaks + pip-audit + Quality Gate Fail-Closed)` → `3. Túnel Cloudflare HTTPS y n8n (Docker) + GitHub Remote MCP` → `4. 3 Agentes IA secuenciales (OWASP, Secretos/CVEs, Remediación) con OpenRouter` → `5. Validación JSON Schema + RAG OWASP (pgvector) + Auditoría PostgreSQL` → `6. Decisión Humana (Dictamen formal + Aprobación obligatoria)`.
- **Pie de diagrama:** *Línea continua: flujo principal · Línea punteada: MCP, RAG OWASP o auditoría | Híbrido · Nube + Docker local.*

### Lámina 3 — Specs, datos, trazabilidad y pruebas (`1:15 – 2:00` | 45 s)
- **Encabezado:** `02 · ELEMENTOS CLAVE DE LA ENTREGA` · `INGENIERÍA · 03 / 05`
- **4 tarjetas horizontales (3 neutras + foco único IKB en pruebas/gate):**
  1. **`01 / SPECS` — Reglas de negocio fail-closed:** Outcome, arquitectura, API y criterios formalizados; diff encapsulado contra *prompt injection* y regla determinista que calcula el bloqueo (`CONTRATO JSON VERIFICADO`).
  2. **`02 / MODELO DE DATOS` — Esquema dual relacional y vectorial:** SQLite soporta usuarios, catálogo y órdenes de VulnStore; PostgreSQL almacena guías OWASP en `pgvector` y la bitácora de auditoría por PR (`SQLITE + POSTGRESQL PGVECTOR`).
  3. **`03 / GIT · PRS · SKILLS` — Autoría trazable y roles versionados:** Ramas, Issues, PRs y commits identifican autoría humana o de agente; 3 archivos `SKILL.md` gobiernan cada agente auditor (`HUMANO · AGENTE · 3 SKILLS`).
  4. **`04 / PRUEBAS Y GATE` *(foco IKB)* — Pruebas unitarias y CI automático:** Suite unitaria de la aplicación y del validador, escaneo automático en cada PR y protección estricta de `main` con aprobación manual (`BRANCH PROTECTION ACTIVA`).

### Lámina 4 — Decisiones de ingeniería ante retos reales (`2:00 – 2:35` | 35 s)
- **Encabezado:** `03 · BITÁCORA DE DESARROLLO CON IA` · `AI DEV LOG · 04 / 05`
- **Bloque Izquierdo (negro) — Dirección Humana y Roles de Agentes:**
  - **Director Humano · C. Valdespino:** Alcance, criterio de riesgo y control final (arquitectura gratuita, privilegio mínimo en credenciales, claridad del flujo y estándar ejecutivo de dictámenes sin ruido).
  - **Roles de Agentes IA:** *Desarrollo* (pipelines CI, contratos, guías OWASP y tests) y *Operación* (auditor OWASP, auditor de secretos/CVEs y proponente de parches).
- **Columna Derecha — 3 tarjetas numeradas de retos resueltos en vivo:**
  1. **`01` · Compatibilidad Git SHA-256 y entorno seguro:** clonado nativo en CI con limpieza inmediata de credenciales y migración del orquestador a variables aisladas (`$env`) con validación en tiempo constante.
  2. **`02` · Latencia y límites de tasa en modelos gratuitos:** encadenar los 3 agentes secuencialmente con reintentos estabilizó la auditoría entre `16 y 58 s` (superando los timeouts de `> 100 s`).
  3. **`03` · Contención fail-closed ante código dentro de JSON:** cuando bloques de código sugerido rompían el extractor, la política *fail-closed* bloqueó el PR y evitó falsos aprobados hasta validar el objeto estructurado directamente.

### Lámina 5 — Resultados verificados y transición a evidencia operativa (`2:35 – 4:00` | 1 min 25 s)
- **Mitad Izquierda (IKB `#002FA7` + ASCII) — `04 · RESULTADOS VERIFICADOS (05 / 05)`:**
  - Titular: **`5 PULL REQUESTS AUDITADOS EN VIVO` → "4 de 4 bloqueados. Cero falsos positivos."**
  - Resumen: Auditoría promedio en **`38.2 s`** frente a 15–30 min manuales, manteniendo control humano total sobre la rama principal.
  - **3 KPIs destacados:** **`100%`** (`RIESGOS CONTENIDOS`) · **`38.2s`** (`LATENCIA MEDIA`) · **`0→1`** (`IDOR SEMÁNTICO`).
- **Mitad Derecha (papel) — `EVIDENCIA OPERATIVA` (3 bloques numerados):**
  1. **`01` · Contención comprobada en 4 categorías de riesgo:** Inyección SQL (`40 s`), credenciales redactadas (`50 s`), librería con CVEs (`58 s`) y acceso indebido IDOR detectado con Semgrep en cero (`26 s`).
  2. **`02` · Flujo sin fricción bajo aprobación humana:** Cambio seguro con consultas ORM parametrizadas aprueba los controles en `16.4 s` con cero hallazgos, sujeto siempre a revisión manual final.
  3. **`03` · Trazabilidad completa del ciclo operativo:** Orquestación en n8n con 3 agentes, Skills, RAG OWASP y GitHub MCP, conectada a dictámenes formales en GitHub y métricas en PostgreSQL.
  - Pie: `CHRISTIAN VALDESPINO · 8-1014-2353 · UTP FISC 2026`.
  - *(Transición natural a pestañas en vivo al cerrar el punto `03`: n8n → PRs en GitHub → PostgreSQL `v_pr_review_metrics`.)*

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
  > *(Antes de iniciar la sesión: asegúrate de tener **Docker Desktop encendido** con el stack levantado y ejecutar `.\devsecops\scripts\sync_tunnel_url.ps1` si el túnel de Cloudflare cambió de URL. Cambia a las pestañas ya abiertas — 80 segundos exactos)*
  1. *(15 s)* En **n8n (`localhost:5678`)**: señala las 4 zonas de color: recepción + `X-Webhook-Secret` + carga de `SKILL.md`, los 3 agentes secuenciales con RAG `pgvector` y GitHub MCP, validación JSON + PostgreSQL y respuesta al Quality Gate.
  2. *(25 s)* En **GitHub PR #1 (`test/sql-injection`) y PR #13 (`test/idor`)** *(ejemplos principales en formato empresarial sin emojis)*: muestra el comentario estructurado detectando SQLi en `app/routes/store.py:14-15` con remediación ORM y el hallazgo semántico IDOR en `app/routes/orders.py:45` (donde Semgrep dio `0`), más el botón **Merge bloqueado** (Quality Gate fallido + Branch Protection).
  3. *(20 s)* En **GitHub PR #2 (`test/safe-query`)**: muestra ambos checks en verde (`16.43 s`, `0` hallazgos) y señala que aun en verde GitHub exige **aprobación manual** (`Review required`).
  4. *(20 s)* En **PowerShell**: muestra la salida de `SELECT * FROM v_pr_review_metrics;` en PostgreSQL como evidencia trazable (incluyendo latencia y `estimated_cost_usd`).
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

- [x] **Nombre y cédula completados (`Christian Valdespino · 8-1014-2353`):** integrados en la Lámina 1, Lámina 4, Lámina 5, `README.md`, `specs/outcome.md` y `specs/ai-log.md`.
- [x] **Presentación definitiva de 5 láminas consolidada (Swiss International `ikb`):** disponible en `docs/presentation/index.html` (con Modo Presentador `P` y `motion.min.js` offline), `docs/presentation/Presentacion_Final_DevSecOps_PRs.pdf` y `docs/presentation/Presentacion_Final_DevSecOps_PRs.pptx`.
- [x] **Benchmark en vivo completado (5/5 PRs):** PR #1, #11, #12, #13 y #2 verificados en GitHub y registrados en PostgreSQL (`v_pr_review_metrics`).
- [ ] **Preparación previa a la demo en vivo:** encender **Docker Desktop**, verificar que los contenedores de `docker-compose.devsecops.yml` estén saludables (`n8n`, `postgres`, `tunnel`) y ejecutar `.\devsecops\scripts\sync_tunnel_url.ps1` para sincronizar la URL del túnel en GitHub Actions; dejar listas las pestañas de **n8n**, **PR #1** y **PR #13** (ejemplos principales en formato empresarial sin emojis), **PR #2** (control seguro con `Review required`) y terminal con `SELECT * FROM v_pr_review_metrics;`.
- [ ] **Acceso al repositorio `Chrisvlj/TOPICOS`:** actualmente es privado; antes de las 5:30 PM del 16 de diciembre, agrega al Prof. Regis Rivera como colaborador (o hazlo público tras rotar tus credenciales de prueba).
- [ ] **Rotar tus credenciales de prueba** (clave de OpenRouter y PAT de GitHub usados durante las pruebas) y actualizarlas en `.env.devsecops` / n8n si decides hacer el repo público.
- [ ] **Ensayar con cronómetro** para cerrar en **3:45 – 4:00 min** exactos.
- [ ] **Subir la entrega en MS Teams antes de las 5:30 PM** del 16 de diciembre y llegar puntual a las **6:30 PM al Salón 3-320**.
