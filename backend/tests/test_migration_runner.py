"""Migration runner parsing and safety checks."""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "backend"))


def test_split_sql_statements_preserves_quoted_semicolons_and_comments():
    from app.database.migration_runner import split_sql_statements

    script = """
    -- comment with a ; delimiter
    ALTER TABLE reports ADD COLUMN note TEXT DEFAULT 'one; two';
    /* block ; comment */ SELECT "semicolon;identifier";
    DO $body$ BEGIN RAISE NOTICE 'inside;body'; END $body$;
    """
    statements = split_sql_statements(script)
    assert len(statements) == 3
    assert "'one; two'" in statements[0]
    assert '"semicolon;identifier"' in statements[1]
    assert "'inside;body'" in statements[2]


def test_existing_migrations_are_ordered_and_additive():
    from app.database.migration_runner import migration_files

    files = migration_files()
    assert [path.name for path in files] == [
        "001_init.sql", "002_research_reports.sql", "003_research_reports.sql"
    ]
    migration_002 = Path(files[1]).read_text(encoding="utf-8").upper()
    assert "ADD COLUMN IF NOT EXISTS" in migration_002
    assert "CREATE INDEX IF NOT EXISTS" in migration_002
    assert "DROP TABLE" not in migration_002
    assert "TRUNCATE" not in migration_002


def test_research_report_migration_is_separate_and_non_destructive():
    from app.database.migration_runner import migration_files

    files = migration_files()
    assert [path.name for path in files][-1] == "003_research_reports.sql"
    migration = Path(files[-1]).read_text(encoding="utf-8").upper()
    assert "CREATE TABLE IF NOT EXISTS RESEARCH_REPORTS" in migration
    assert "REPORT_ID VARCHAR(100) PRIMARY KEY" in migration
    assert "REPORT_DATA JSONB NOT NULL" in migration
    assert "DROP TABLE" not in migration
    assert "TRUNCATE" not in migration
