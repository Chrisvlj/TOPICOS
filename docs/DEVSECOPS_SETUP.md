# Guía de puesta en marcha DevSecOps (Windows + Docker Desktop + GitHub Actions + n8n)

Esta guía explica cómo levantar y conectar el flujo completo de revisión automatizada de seguridad de Pull Requests para **VulnStore**.

## Arquitectura implementada

1. **GitHub Actions (`.github/workflows/security-quality-gate.yml`)** ejecuta en Ubuntu las pruebas base (`pytest`) y los tres escáneres deterministas sin IA: **Semgrep**, **Gitleaks** y **`pip-audit`**.
2. **`devsecops/scripts/evaluate_gate.py`** envía el diff del PR y los reportes normalizados al webhook de **n8n** con el encabezado `X-Webhook-Secret`.
3. **n8n + PostgreSQL (`pgvector`)** en Docker Desktop (`docker-compose.devsecops.yml`) carga los `SKILL.md` versionados en `skills/`, ejecuta los 3 agentes especializados con **RAG sobre guías OWASP** (`devsecops/rag/owasp/`) y **GitHub MCP** (`https://api.githubcopilot.com/mcp/`), valida el JSON resultante y guarda cada ejecución en `pr_review_runs`.
4. **GitHub Actions** vuelve a validar el JSON (modo *fail-closed*), publica/actualiza el comentario en el PR y **bloquea el merge** si hay hallazgos `critical` o `high`. La integración siempre requiere **aprobación manual**.

---

## Paso 1. Sin dominio propio: Cloudflare Quick Tunnel incluido en Docker

No necesitas comprar un dominio ni configurar un túnel con DNS en Cloudflare Zero Trust. El archivo `docker-compose.devsecops.yml` ya incluye el servicio `tunnel` (`cloudflare/cloudflared:latest`), que genera automáticamente una URL HTTPS pública y gratuita (`https://<aleatorio>.trycloudflare.com`) apuntando a `n8n:5678`.

> **Nota:** cada vez que reinicies el contenedor `tunnel` se asignará una nueva URL `*.trycloudflare.com`. Cuando eso ocurra, solo ejecuta `.\devsecops\scripts\sync_tunnel_url.ps1` para actualizar automáticamente `.env.devsecops` y el secreto `N8N_WEBHOOK_URL` en GitHub.

---

## Paso 2. Configurar variables y levantar n8n + PostgreSQL (`pgvector`)

1. Crea tu archivo local de entorno (está ignorado en `.gitignore`):

```powershell
Copy-Item .env.devsecops.example .env.devsecops
```

2. Edita `.env.devsecops` y define valores propios para:
   - `POSTGRES_PASSWORD`
   - `N8N_ENCRYPTION_KEY` (mínimo 32 caracteres aleatorios)
   - `DEVSECOPS_WEBHOOK_SECRET` (secreto compartido que luego registrarás en GitHub Secrets)
   - `DEVSECOPS_LLM_MODEL` (`google/gemma-4-31b-it:free` por defecto)
   - `DEVSECOPS_EMBEDDING_MODEL` (`nvidia/nemotron-3.5-embed-1b:free` por defecto)

3. Levanta PostgreSQL (`pgvector`) y `n8n`:

```powershell
docker compose --env-file .env.devsecops -f docker-compose.devsecops.yml up -d
```

4. Abre `http://localhost:5678` y crea tu cuenta local de administrador en n8n.

---

## Paso 3. Crear las 3 credenciales en n8n

En n8n ve a **Credentials → Add Credential** y crea:

### 1. Postgres (`Postgres DevSecOps (devsecops)`)
- **Host:** `postgres`
- **Port:** `5432`
- **Database:** `devsecops`
- **User:** el valor de `POSTGRES_USER` (por defecto `devsecops`)
- **Password:** el valor de `POSTGRES_PASSWORD`

### 2. OpenRouter API (`OpenAI API` — modelos gratuitos de chat y embeddings)
- **Base URL:** `https://openrouter.ai/api/v1`
- **API Key:** tu clave `sk-or-v1-...` de OpenRouter.
- **Modelo de Chat (`DEVSECOPS_LLM_MODEL`):** `google/gemma-4-31b-it:free` *(si el pool compartido gratuito devuelve HTTP `429`, puedes cambiarlo a `openrouter/free` o vincular una clave gratuita de Google AI Studio en [OpenRouter BYOK](https://openrouter.ai/workspaces/default/byok)).*
- **Modelo de Embeddings (`DEVSECOPS_EMBEDDING_MODEL`):** `nvidia/nemotron-3.5-embed-1b:free` *(2048 dimensiones, \$0, soportado directamente por `owasp_rag_documents`).*

> **Importante:** el modelo de embeddings configurado en `.env.devsecops` es leído automáticamente por el workflow de ingesta RAG y por los 3 agentes del workflow principal.

### 3. GitHub MCP Bearer Auth (`Header Auth` / `Bearer Auth`)
- Tipo de credencial: **Bearer Auth** (`httpBearerAuth`).
- **Token:** un **GitHub Fine-Grained Personal Access Token (PAT)** limitado solo al repositorio `Chrisvlj/TOPICOS` con permisos mínimos:
  - `Contents`: **Read-only**
  - `Pull requests`: **Read and write** (o **Read-only** si dejas `DEVSECOPS_POST_COMMENT_FROM_N8N=false`, porque GitHub Actions publica el comentario).
  - `Metadata`: **Read-only**

---

## Paso 4. Importar workflows e indexar las guías OWASP (RAG)

1. En n8n importa **`devsecops/workflows/owasp-rag-ingest.n8n.json`**.
   - Asigna tus credenciales `Postgres DevSecOps (devsecops)` y `OpenRouter API` en los nodos correspondientes.
   - Haz clic en **Execute workflow** una vez para indexar los 5 archivos de `devsecops/rag/owasp/*.md` en PostgreSQL (`owasp_rag_documents`).
2. En n8n importa **`devsecops/workflows/pr-security-review.n8n.json`**.
   - Asigna las 3 credenciales (`Postgres DevSecOps (devsecops)`, `OpenRouter API`, `GitHub MCP Bearer Auth`) en los nodos que muestren advertencia de credencial.
   - **Activa** el workflow (switch *Active / Published* en la esquina superior derecha).

---

## Paso 5. Sincronizar la URL del túnel gratuito con GitHub Secrets

Ejecuta el script incluido en PowerShell (lee la URL `*.trycloudflare.com` del contenedor `tunnel`, actualiza `.env.devsecops`, recarga `n8n` sin cambiar la URL y actualiza `N8N_WEBHOOK_URL` + `N8N_WEBHOOK_SECRET` en GitHub con `gh`):

```powershell
.\devsecops\scripts\sync_tunnel_url.ps1
```

> **Nota:** Si aún no has configurado `N8N_WEBHOOK_URL`, GitHub Actions seguirá ejecutando los escáneres deterministas (Semgrep, Gitleaks y `pip-audit`) y aplicando el Quality Gate en modo determinista. Al definir el secreto, el flujo se conecta automáticamente a n8n + agentes IA + RAG.

---

## Paso 6. Activar Branch Protection en `main` (bloqueo obligatorio de merge)

En GitHub (`https://github.com/Chrisvlj/TOPICOS/settings/branches` o **Rulesets**):
1. Protege la rama **`main`**.
2. Activa **Require a pull request before merging** y **Require approvals: 1** (aprobación manual obligatoria).
3. Activa **Require status checks to pass before merging** y selecciona:
   - `Baseline Unit Tests`
   - `Security Quality Gate (Scanners + n8n AI Agents)`
4. Desactiva la opción de omitir reglas para administradores si quieres validar el bloqueo completo en la demostración.

---

## Paso 7. Consultar evidencia y métricas de auditoría en PostgreSQL

Después de ejecutar los PRs de evaluación definidos en `docs/PR_SCENARIOS.md`, consulta la vista de métricas directamente desde PowerShell:

```powershell
docker compose --env-file .env.devsecops -f docker-compose.devsecops.yml exec postgres psql -U devsecops -d devsecops -c "SELECT * FROM v_pr_review_metrics;"
```
