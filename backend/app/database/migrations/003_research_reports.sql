-- Standalone RAG reports must not be attached to analyses or predictions.
-- This additive table preserves report IDs returned by the RAG service.
CREATE TABLE IF NOT EXISTS research_reports (
    report_id VARCHAR(100) PRIMARY KEY,
    query TEXT NOT NULL,
    cancer_type VARCHAR(100),
    report_data JSONB NOT NULL,
    source_references JSONB NOT NULL DEFAULT '[]'::jsonb,
    citation_validation JSONB,
    provider VARCHAR(100),
    model_name VARCHAR(200),
    is_test_fixture BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS ix_research_reports_created_at
    ON research_reports (created_at DESC);
CREATE INDEX IF NOT EXISTS ix_research_reports_is_test_fixture
    ON research_reports (is_test_fixture);

-- Manual rollback is intentionally not automatic: export required records,
-- then remove this standalone table only after explicit operator approval.
