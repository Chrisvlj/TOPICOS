# Spec: Modelo de Datos

El sistema utiliza **dos bases de datos separadas por responsabilidad**:
1. **SQLite (`VulnStore`)**: persistencia transaccional de la aplicación web e-commerce de laboratorio ([app/models.py](../app/models.py)).
2. **PostgreSQL 16 + `pgvector` (`devsecops`)**: almacenamiento vectorial para el RAG de guías OWASP y registro persistente de auditoría/métricas de cada Pull Request ([devsecops/db/init.sql](../devsecops/db/init.sql)). *(Una base adicional `n8n` en el mismo contenedor almacena los metadatos internos de n8n).*

---

## 1. Modelo de Datos — Aplicación `VulnStore` (SQLite / SQLAlchemy)

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    USER ||--o{ COMMENT : writes
    PRODUCT ||--o{ ORDER_ITEM : included_in
    PRODUCT ||--o{ COMMENT : receives
    ORDER ||--|{ ORDER_ITEM : contains

    USER {
        int id PK
        string name "NOT NULL (100)"
        string email UK "NOT NULL (150), indexed"
        string password_hash "NOT NULL (255), Werkzeug hash"
        string role "customer | admin"
        datetime created_at "UTC"
    }

    PRODUCT {
        int id PK
        string name "NOT NULL (120)"
        text description "NOT NULL"
        float price "NOT NULL"
        int stock "NOT NULL, default 0"
        boolean active "NOT NULL, default true"
    }

    ORDER {
        int id PK
        int user_id FK "indexed"
        float total "NOT NULL"
        string status "default pending"
        datetime created_at "UTC"
    }

    ORDER_ITEM {
        int id PK
        int order_id FK "NOT NULL"
        int product_id FK "NOT NULL"
        int quantity "NOT NULL"
        float unit_price "NOT NULL"
    }

    COMMENT {
        int id PK
        int product_id FK "NOT NULL"
        int user_id FK "NOT NULL"
        string body "NOT NULL (1000)"
        datetime created_at "UTC"
    }
```

---

## 2. Modelo de Datos — Plataforma DevSecOps (PostgreSQL 16 + `pgvector`)

```mermaid
erDiagram
    OWASP_RAG_DOCUMENTS {
        uuid id PK "gen_random_uuid()"
        text text "Fragmento de guía OWASP (chunk 900 chars)"
        jsonb metadata "source_file, guide_title, indexed_at"
        vector embedding "Vector semántico (ej. 2048d Nemotron)"
    }

    PR_REVIEW_RUNS {
        uuid id PK "gen_random_uuid()"
        timestamptz created_at "NOW()"
        text repo "Chrisvlj/TOPICOS"
        int pr_number "Número de PR"
        text branch "Rama origen"
        text base_sha "Commit SHA-256 base"
        text head_sha "Commit SHA-256 head"
        text gate_decision "BLOCK | PASS_WITH_MANUAL_APPROVAL"
        boolean schema_valid "Cumplimiento JSON Schema"
        int raw_scanner_findings "Total Semgrep + Gitleaks + pip-audit"
        int confirmed_findings "Hallazgos finales confirmados"
        int critical_high_findings "Hallazgos bloqueantes"
        int false_positives_filtered "Descartados por IA"
        text model_used "Modelo LLM ejecutado"
        int duration_ms "Latencia total en ms"
        jsonb scanners_raw "Evidencia determinista cruda"
        jsonb agent_vuln_output "Salida Agente 1 (OWASP)"
        jsonb agent_secrets_deps_output "Salida Agente 2 (Secretos/Deps)"
        jsonb agent_remediation_output "Salida Agente 3 (Remediación)"
        jsonb validated_report "Reporte JSON final validado"
    }
```

### Diccionario y vistas auxiliares (`devsecops`)
- **`owasp_rag_documents`:** almacena actualmente **16 chunks vectorizados** correspondientes a las 5 guías OWASP en `devsecops/rag/owasp/` (`01-injection-sqli.md` a `05-secrets-and-dependencies.md`). El tipo `vector` sin dimensión fija permite cambiar de proveedor de embeddings sin migrar el esquema.
- **`pr_review_runs`:** tabla de auditoría inmutable (solo `INSERT`) con índices `idx_pr_review_runs_pr` (`repo, pr_number, created_at DESC`) e `idx_pr_review_runs_decision` (`gate_decision, created_at DESC`), más restricción `CHECK (gate_decision IN ('BLOCK', 'PASS_WITH_MANUAL_APPROVAL'))`. El campo `validated_report` (JSONB) incluye `metrics.estimated_cost_usd` (`$0.00` con modelos `:free`, configurable vía `DEVSECOPS_ESTIMATED_COST_USD` para modelos de pago), preservando 100 % de compatibilidad con volúmenes PostgreSQL existentes sin requerir `ALTER TABLE`.
- **Vista `v_pr_review_metrics`:** proyecta directamente los KPIs de evaluación (`pr_number`, `branch`, `gate_decision`, `schema_valid`, conteos de hallazgos, `duration_seconds`, `estimated_cost_usd` extraído de `validated_report->'metrics'->>'estimated_cost_usd'` con respaldo `0.0`, `model_used` y `created_at`) para generar evidencia reproducible del proyecto y trazabilidad de costo.
