-- Inicialización de PostgreSQL + pgvector para VulnStore DevSecOps
-- La base de datos "n8n" es creada automáticamente por POSTGRES_DB=n8n.
-- Aquí se crea la base "devsecops" para el RAG de guías OWASP y el registro de auditoría.

CREATE DATABASE devsecops;

\connect devsecops;

CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Tabla vectorial compatible con el nodo PGVector Vector Store de n8n.
-- El tipo `vector` sin dimensión fija permite usar embeddings de OpenAI (1536),
-- Gemini (768/3072) u otros proveedores sin recrear el esquema.
CREATE TABLE IF NOT EXISTS owasp_rag_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    text TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    embedding vector
);

-- Registro de auditoría y trazabilidad de cada ejecución del flujo de revisión de PR.
CREATE TABLE IF NOT EXISTS pr_review_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    repo TEXT NOT NULL,
    pr_number INTEGER NOT NULL DEFAULT 0,
    branch TEXT NOT NULL DEFAULT '',
    base_sha TEXT NOT NULL DEFAULT '',
    head_sha TEXT NOT NULL DEFAULT '',
    gate_decision TEXT NOT NULL CHECK (gate_decision IN ('BLOCK', 'PASS_WITH_MANUAL_APPROVAL')),
    schema_valid BOOLEAN NOT NULL DEFAULT FALSE,
    raw_scanner_findings INTEGER NOT NULL DEFAULT 0,
    confirmed_findings INTEGER NOT NULL DEFAULT 0,
    critical_high_findings INTEGER NOT NULL DEFAULT 0,
    false_positives_filtered INTEGER NOT NULL DEFAULT 0,
    model_used TEXT NOT NULL DEFAULT '',
    duration_ms INTEGER NOT NULL DEFAULT 0,
    scanners_raw JSONB NOT NULL DEFAULT '{}'::jsonb,
    agent_vuln_output JSONB NOT NULL DEFAULT '{}'::jsonb,
    agent_secrets_deps_output JSONB NOT NULL DEFAULT '{}'::jsonb,
    agent_remediation_output JSONB NOT NULL DEFAULT '{}'::jsonb,
    validated_report JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE INDEX IF NOT EXISTS idx_pr_review_runs_pr ON pr_review_runs (repo, pr_number, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_pr_review_runs_decision ON pr_review_runs (gate_decision, created_at DESC);

-- Vista de métricas para evaluar los indicadores de éxito del proyecto
CREATE OR REPLACE VIEW v_pr_review_metrics AS
SELECT
    repo,
    pr_number,
    branch,
    head_sha,
    gate_decision,
    schema_valid,
    raw_scanner_findings,
    confirmed_findings,
    critical_high_findings,
    false_positives_filtered,
    ROUND(duration_ms / 1000.0, 2) AS duration_seconds,
    COALESCE((validated_report->'metrics'->>'estimated_cost_usd')::numeric, 0.0) AS estimated_cost_usd,
    model_used,
    created_at
FROM pr_review_runs
ORDER BY created_at DESC;
