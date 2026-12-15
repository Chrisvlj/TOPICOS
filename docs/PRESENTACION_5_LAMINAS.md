# Guía de Presentación y Defensa — Proyecto Final (Máx. 5 Láminas / 4 Minutos)

**Curso:** Tópicos Especiales II — U.T.P. F.I.S.C. (`1GS-241 II 2026`)  
**Estudiante:** Christian Valdespino (`8-1014-2353`)  
**Docente:** Prof. Regis Rivera  
**Archivos oficiales:** [index.html](presentation/index.html) (Modo Presentador `P`) · [PDF](presentation/Presentacion_Final_DevSecOps_PRs.pdf) · [PPTX](presentation/Presentacion_Final_DevSecOps_PRs.pptx)  
**Entrega MS Teams:** Máximo **16 de diciembre, 5:30 PM**  
**Exposición:** **16 de diciembre, 6:30 PM – 8:30 PM, Salón 3-320**  
**Ponderación:** `40 %` Repo/Issues/Commits/Specs/App + **`60 %` Presentación y Respuestas a Dudas**

---

## 1. Estructura exacta de las 5 láminas (límite estricto: 5 diapositivas)

> **Regla de oro visual:** poco texto por lámina (máximo 4–5 viñetas cortas), letra grande (`>= 18 pt`) y apoyo visual con tus diagramas `.drawio` exportados a PNG desde [app.diagrams.net](https://app.diagrams.net/).

### Lámina 1 — Revisión Automatizada de Seguridad en Pull Requests mediante Agentes de IA (`0:00 – 0:30` | 30 s)
- **Subtítulo:** *Cómo acelerar el ciclo de desarrollo con sistemas multiagente sin comprometer la calidad ni el control humano*
- **Metadatos:** Autor *(editable en PowerPoint)* | Docente: Prof. Regis Rivera | Caso de Estudio: Aplicación Web VulnStore
- **3 pilares ejecutivos:**
  - **El Desafío:** La generación asistida de código acelera entregas, pero expone la rama principal a fallos OWASP, credenciales filtradas y librerías vulnerables si la revisión manual es inconsistente.
  - **La Propuesta:** Flujo híbrido que combina análisis estático determinista con tres agentes especializados de IA para auditar cada cambio, explicar el impacto técnico y proponer código seguro.
  - **Gobernanza y Alcance:** Cobertura acotada a código, secretos y dependencias con trazabilidad en base de datos, bloqueo preventivo automático y aprobación humana obligatoria.
- **Principio de diseño:** *"El agente propone, las herramientas verifican y la persona decide."*

### Lámina 2 — Del Diseño Inicial a un Pipeline Híbrido de Seguridad (`0:30 – 1:15` | 45 s)
- **Comparativa visual sobria (2 colores + neutros, sin cruces de líneas):**
  - **Arriba (Diseño Inicial):** Flujo lineal centralizado en el orquestador local (*Pull Request → Orquestador Local → Escáneres en Host → Agentes IA + RAG → Revisión Manual*).
  - **Centro (Arquitectura Final):** Pipeline híbrido (*Pull Request → Escaneo en CI → Túnel HTTPS → Orquestación Multiagente Secuencial en n8n [1. Agente OWASP → 2. Secretos y CVEs → 3. Remediación]* conectado sin cruces a *GitHub MCP*, *RAG OWASP*, *LLM + Skills* y *Auditoría SQL*, con retorno *JSON validado → Quality Gate Fail-Closed → Decisión Humana*).
- **3 cambios clave y por qué:**
  1. **Escaneo aislado sobre el diff:** Semgrep solo sobre líneas modificadas, Gitleaks y `pip-audit` en CI eliminaron fallos locales y ruido en código legado.
  2. **Conectividad híbrida segura:** Túnel cifrado que vincula GitHub con el orquestador local en contenedores sin abrir puertos ni comprar dominio.
  3. **Datos y contexto unificados:** Una sola instancia PostgreSQL integra el índice vectorial OWASP (`pgvector`) y la auditoría junto con lectura contextual vía GitHub MCP.

### Lámina 3 — Base Técnica: Especificaciones, Datos, Trazabilidad y Pruebas (`1:15 – 2:00` | 45 s)
- **4 elementos elegidos de la entrega en cuadrícula limpia 2×2:**
  1. **01 · Especificaciones y Reglas de Negocio (`Specs`):** Documentación formal, política *Fail-Closed* y defensa contra *Prompt Injection* con bloqueo determinista.
  2. **02 · Modelo de Datos Dual (`Modelo de datos`):** Base transaccional relacional de la tienda (SQLite) más memoria semántica OWASP y bitácora auditable en PostgreSQL.
  3. **03 · Trazabilidad Humano-Agente y Skills (`Git · Issues · Skills`):** Ramas protegidas, tareas, PRs y commits identificables, 3 archivos *Skills* versionados y dictamen técnico sin ruido visual.
  4. **04 · Pruebas Unitarias y Automatizadas (`Pruebas y Quality Gate`):** Pruebas unitarias de la aplicación y del validador, escaneo continuo en cada PR y rama principal protegida incluso para administradores.

### Lámina 4 — Dirección Humana, Roles de Agentes y Retos Resueltos en Vivo (`2:00 – 2:35` | 35 s)
- **Izquierda (40 %) — Jefe / Director del Proyecto y Roles Multiagente:**
  - **Control Humano y Criterio:** Definió problema, alcance acotado, arquitectura inicial, infraestructura híbrida gratuita, credenciales mínimas y estándar visual.
  - **Roles Definidos por Fase:** Agente de ingeniería en desarrollo + 3 agentes en operación (auditor OWASP + RAG, auditor de secretos/CVEs y proponente de parche seguro).
- **Derecha (60 %) — 4 decisiones técnicas ante retos reales de integración:**
  1. **Compatibilidad Git SHA-256 en CI** mediante clonado nativo autenticado y limpieza inmediata de credenciales temporales.
  2. **Aislamiento del entorno de ejecución en el orquestador** con configuración controlada y comparación criptográfica en tiempo constante.
  3. **Latencia y límites de tasa bajo inferencia gratuita** estabilizados entre `16 y 58 s` encadenando agentes con reintentos.
  4. **Contención Fail-Closed frente a código anidado en JSON** impidiendo falsos aprobados hasta validar el objeto directamente.

### Lámina 5 — Validación en Pull Requests Reales: Detección Semántica sin Ruido (`2:35 – 4:00` | 1 min 25 s)
- **4 indicadores destacados:** **`100 % (4/4)`** cambios vulnerables contenidos | **`0`** falsos positivos | **`38.2 s`** tiempo promedio | **`0 → 1 Alto`** falla lógica IDOR detectada donde el escáner estático dio cero.
- **Tabla comparativa sobria de los 5 Pull Requests evaluados:** PR #1 Inyección SQL (`40.0 s`), PR #11 Credenciales Expuestas (`50.3 s`), PR #12 Librería Vulnerable (`57.8 s`), **PR #13 Acceso Indebido IDOR (`26.5 s`, `0 alertas` → `1 Alto` por Agentes + RAG)** y PR #2 Búsqueda Segura (`16.4 s`, `REVISIÓN HUMANA`).
- **Franja inferior — Paso a Pantalla · Demo en Vivo (~80 s):** `1. Flujo en n8n` · `2. Bloqueo Preventivo` · `3. Control Humano` · `4. Trazabilidad SQL`.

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

- [x] **Nombre y cédula completados (`Christian Valdespino · 8-1014-2353`):** integrados en la Lámina 1, Lámina 4, Lámina 5, `README.md`, `specs/outcome.md` y `specs/ai-log.md`.
- [x] **Presentación definitiva de 5 láminas consolidada (Swiss International `ikb`):** disponible en `docs/presentation/index.html` (con Modo Presentador `P` y `motion.min.js` offline), `docs/presentation/Presentacion_Final_DevSecOps_PRs.pdf` y `docs/presentation/Presentacion_Final_DevSecOps_PRs.pptx`.
- [x] **Benchmark en vivo completado (5/5 PRs):** PR #1, #11, #12, #13 y #2 verificados en GitHub y registrados en PostgreSQL (`v_pr_review_metrics`).
- [ ] **Acceso al repositorio `Chrisvlj/TOPICOS`:** actualmente es privado; antes de las 5:30 PM del 16 de diciembre, agrega al Prof. Regis Rivera como colaborador (o hazlo público tras rotar tus credenciales de prueba).
- [ ] **Rotar tus credenciales de prueba** (clave de OpenRouter y PAT de GitHub usados durante las pruebas) y actualizarlas en `.env.devsecops` / n8n si decides hacer el repo público.
- [ ] **Ensayar con cronómetro** para cerrar en **3:45 – 4:00 min** exactos.
- [ ] **Subir la entrega en MS Teams antes de las 5:30 PM** del 16 de diciembre y llegar puntual a las **6:30 PM al Salón 3-320**.
