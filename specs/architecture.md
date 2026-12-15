# Spec: Architecture (Original vs. Final y Decisiones Técnicas)

## 1. Diagramas editables en el repositorio
- **Arquitectura de alto nivel (original enviada al profesor):** [docs/diagrams/arquitectura_original.drawio](../docs/diagrams/arquitectura_original.drawio)
- **Arquitectura final implementada:** [docs/diagrams/arquitectura_final.drawio](../docs/diagrams/arquitectura_final.drawio)

---

## 2. Diagrama de la arquitectura final (Mermaid)

```mermaid
flowchart LR
    subgraph GH["1. GitHub (Chrisvlj/TOPICOS)"]
        PR["Pull Request + Template + CODEOWNERS"]
        BP["Branch Protection (main)"]
    end

    subgraph CI["2. GitHub Actions (Ubuntu)"]
        UT["Checkout SHA-256 + pytest"]
        SC["Semgrep (diff-aware) + Gitleaks + pip-audit"]
        EV["evaluate_gate.py (normaliza + redacta secretos)"]
        QG["Quality Gate Fail-Closed + Comentario PR"]
    end

    subgraph LOC["3. Docker Desktop Local"]
        CF["Cloudflare Quick Tunnel (*.trycloudflare.com)"]
        N8N["n8n v3.5.8 (Webhook + X-Webhook-Secret + SKILL.md)"]
        subgraph AG["Agentes Secuenciales IA"]
            A1["Agente 1: secure-code-review"]
            A2["Agente 2: secrets-and-deps"]
            A3["Agente 3: fix-proposal"]
        end
        VAL["Validación JSON Schema + Red Determinista"]
        PG[("PostgreSQL 16 + pgvector\n• owasp_rag_documents (RAG)\n• pr_review_runs (Auditoría)")]
    end

    subgraph EXT["Servicios Externos"]
        OR["OpenRouter Cloud\n(LLM Chat + Embeddings gratis)"]
        MCP["GitHub Remote MCP\napi.githubcopilot.com/mcp/"]
    end

    subgraph HUM["4. Decisión Humana"]
        REV["Revisor aprueba o solicita cambios"]
    end

    PR --> UT --> SC --> EV
    EV -->|"HTTPS POST + X-Webhook-Secret"| CF --> N8N
    N8N --> A1 --> A2 --> A3 --> VAL
    OR -.-> A1 & A2 & A3
    PG -.->|"RAG OWASP"| A1 & A2 & A3
    MCP -.->|"Contexto repo"| A1 & A2
    VAL -.->|"INSERT auditoría"| PG
    VAL -->|"JSON validado (HTTP 200)"| QG
    QG -.-> BP
    QG --> REV
```

---

## 3. Evolución: Arquitectura Original vs. Arquitectura Final

| Dimensión | Diseño Original | Arquitectura Final Implementada | Justificación técnica (ADR) |
| --- | --- | --- | --- |
| **Ejecución de escáneres** | n8n invocaba directamente Semgrep, Gitleaks y `npm`/`pip-audit` | **GitHub Actions (Ubuntu)** corre `pytest`, Semgrep (*diff-aware*), Gitleaks y `pip-audit` y envía los resultados + diff a n8n | Evita incompatibilidades de Semgrep nativo en Windows, garantiza un entorno Linux limpio y reproducible por PR y genera artifacts auditables en GitHub |
| **Alcance de Semgrep** | Escaneo general del repositorio | **Semgrep *diff-aware*** sobre los archivos de aplicación modificados en el PR | Eliminó 11 alertas heredadas de archivos no modificados y dejó `0` falsos positivos en PRs seguros (`test/safe-query`) |
| **Exposición del webhook** | Webhook directo hacia n8n | **Cloudflare Quick Tunnel** (`cloudflare/cloudflared:latest`) integrado en Docker + `sync_tunnel_url.ps1` | Permite HTTPS público (`*.trycloudflare.com`) hacia n8n local con costo **\$0 y sin comprar dominio propio** |
| **Orquestación de agentes** | Paralelo / secuencial genérico | **Secuencial** (`Agente 1 → Agente 2 → Agente 3`) con 3 reintentos (`5 s`) | Reduce colisiones `HTTP 429` en modelos gratuitos en la nube y mantiene trazabilidad limpia entre etapas |
| **RAG + Logs + BD de n8n** | Base vectorial y logs separados | **Un solo contenedor PostgreSQL 16 + `pgvector`** (`n8n` + `devsecops`) | Simplifica el despliegue en Docker Desktop; la columna `embedding vector` sin dimensión fija soporta OpenAI (1536d), Gemini (768d) y Nemotron (2048d) |
| **GitHub MCP** | Servidor MCP genérico | **GitHub Remote MCP oficial** (`https://api.githubcopilot.com/mcp/`) con Fine-Grained PAT mínimo | Evita mantener un contenedor MCP extra y funciona nativamente con el nodo `mcpClientTool` (`httpStreamable`) de n8n |
| **Checkout en CI** | `actions/checkout@v4` estándar | **`git clone` nativo compatible con Git SHA-256** | `Chrisvlj/TOPICOS` usa hashes Git SHA-256 (64 caracteres); `actions/checkout@v4` inicializaba SHA-1 y fallaba al hacer `fetch` |

---

## 4. Componentes desplegados

- **Aplicación objetivo (`VulnStore`):** Flask 3, SQLAlchemy, Flask-Login, Flask-WTF, SQLite, Gunicorn (`docker-compose.yml`).
- **Stack DevSecOps (`docker-compose.devsecops.yml`):**
  - `postgres` (`pgvector/pgvector:pg16`)
  - `n8n` (`docker.n8n.io/n8nio/n8n:latest`, v3.5.8) con volúmenes solo-lectura `/data/skills`, `/data/owasp`, `/data/schemas`, `/data/workflows`
  - `tunnel` (`cloudflare/cloudflared:latest`) apuntando a `http://n8n:5678`
- **Workflows de n8n:**
  - Principal: `devsecops/workflows/pr-security-review.n8n.json` (*VulnStore DevSecOps — Revisión de Seguridad de PRs*)
  - Auxiliar RAG: `devsecops/workflows/owasp-rag-ingest.n8n.json` (*VulnStore DevSecOps — [RAG] Indexación de Guías OWASP*)
