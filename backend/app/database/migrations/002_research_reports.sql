-- BSPAI 002: additive structured-research report fields.
-- Safe to run on an existing 001 database; every statement is idempotent.
ALTER TABLE reports ADD COLUMN IF NOT EXISTS query TEXT;
ALTER TABLE reports ADD COLUMN IF NOT EXISTS cancer_type VARCHAR(100);
ALTER TABLE reports ADD COLUMN IF NOT EXISTS evidence_summary TEXT;
ALTER TABLE reports ADD COLUMN IF NOT EXISTS biological_rationale TEXT;
ALTER TABLE reports ADD COLUMN IF NOT EXISTS cancer_relevance TEXT;
ALTER TABLE reports ADD COLUMN IF NOT EXISTS mechanism TEXT;
ALTER TABLE reports ADD COLUMN IF NOT EXISTS ml_prediction_interpretation TEXT;
ALTER TABLE reports ADD COLUMN IF NOT EXISTS claims_and_citations JSONB NOT NULL DEFAULT '[]';
ALTER TABLE reports ADD COLUMN IF NOT EXISTS prediction_information JSONB;
ALTER TABLE reports ADD COLUMN IF NOT EXISTS generation_metadata JSONB NOT NULL DEFAULT '{}';
ALTER TABLE reports ADD COLUMN IF NOT EXISTS is_test_fixture BOOLEAN NOT NULL DEFAULT FALSE;

CREATE INDEX IF NOT EXISTS ix_reports_is_test_fixture ON reports (is_test_fixture);
