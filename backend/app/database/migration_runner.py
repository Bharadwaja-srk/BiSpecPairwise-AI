"""Apply ordered SQL migrations once, transactionally, at backend startup."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

MIGRATIONS_DIR = Path(__file__).with_name("migrations")
MIGRATION_TABLE = "bspai_schema_migrations"
_ADVISORY_LOCK_ID = 0x4253504149  # "BSPAI"
_MIGRATION_NAME = re.compile(r"^[0-9]+_[A-Za-z0-9_-]+\.sql$")
_DOLLAR_TAG = re.compile(r"\$[A-Za-z_0-9]*\$")


def split_sql_statements(script: str) -> list[str]:
    """Split a migration into statements without splitting quoted semicolons."""
    statements: list[str] = []
    current: list[str] = []
    i = 0
    quote: str | None = None
    dollar_tag: str | None = None
    line_comment = False
    block_comment_depth = 0

    while i < len(script):
        char = script[i]
        nxt = script[i + 1] if i + 1 < len(script) else ""

        if line_comment:
            if char == "\n":
                line_comment = False
                current.append("\n")
            i += 1
            continue
        if block_comment_depth:
            if char == "/" and nxt == "*":
                block_comment_depth += 1
                i += 2
            elif char == "*" and nxt == "/":
                block_comment_depth -= 1
                i += 2
            else:
                i += 1
            continue
        if dollar_tag:
            if script.startswith(dollar_tag, i):
                current.append(dollar_tag)
                i += len(dollar_tag)
                dollar_tag = None
            else:
                current.append(char)
                i += 1
            continue
        if quote:
            current.append(char)
            if char == quote:
                if nxt == quote:
                    current.append(nxt)
                    i += 2
                    continue
                quote = None
            i += 1
            continue

        if char == "-" and nxt == "-":
            line_comment = True
            current.append(" ")
            i += 2
            continue
        if char == "/" and nxt == "*":
            block_comment_depth = 1
            current.append(" ")
            i += 2
            continue
        if char in ("'", '"'):
            quote = char
            current.append(char)
            i += 1
            continue
        if char == "$":
            match = _DOLLAR_TAG.match(script, i)
            if match:
                dollar_tag = match.group(0)
                current.append(dollar_tag)
                i = match.end()
                continue
        if char == ";":
            statement = "".join(current).strip()
            if statement:
                statements.append(statement)
            current.clear()
            i += 1
            continue

        current.append(char)
        i += 1

    if quote or dollar_tag or block_comment_depth:
        raise ValueError("unterminated quoted string or block comment in migration")
    statement = "".join(current).strip()
    if statement:
        statements.append(statement)
    return statements


def migration_files() -> list[Path]:
    """Return the supported numbered SQL migrations in lexical order."""
    files = sorted(MIGRATIONS_DIR.glob("*.sql"))
    invalid = [path.name for path in files if not _MIGRATION_NAME.fullmatch(path.name)]
    if invalid:
        raise ValueError(f"migration filenames must be numbered SQL files: {invalid}")
    return files


async def apply_migrations(engine: AsyncEngine) -> list[str]:
    """Apply pending migrations atomically while serializing backend startups."""
    applied_now: list[str] = []
    async with engine.begin() as connection:
        await connection.execute(
            text("SELECT pg_advisory_xact_lock(:lock_id)"),
            {"lock_id": _ADVISORY_LOCK_ID},
        )
        await connection.execute(
            text(
                f"CREATE TABLE IF NOT EXISTS {MIGRATION_TABLE} ("
                "version VARCHAR(255) PRIMARY KEY, "
                "checksum CHAR(64) NOT NULL, "
                "applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW())"
            )
        )
        rows = await connection.execute(
            text(f"SELECT version, checksum FROM {MIGRATION_TABLE}")
        )
        applied = {row.version: row.checksum for row in rows}

        for path in migration_files():
            version = path.name
            contents = path.read_text(encoding="utf-8")
            checksum = hashlib.sha256(contents.encode("utf-8")).hexdigest()
            previous = applied.get(version)
            if previous is not None:
                if previous.strip() != checksum:
                    raise RuntimeError(
                        f"applied migration {version} has changed; refusing startup"
                    )
                continue

            statements = split_sql_statements(contents)
            if not statements:
                raise RuntimeError(f"migration {version} contains no SQL statements")
            for statement in statements:
                await connection.exec_driver_sql(statement)
            await connection.execute(
                text(
                    f"INSERT INTO {MIGRATION_TABLE} (version, checksum) "
                    "VALUES (:version, :checksum)"
                ),
                {"version": version, "checksum": checksum},
            )
            applied_now.append(version)

    return applied_now
