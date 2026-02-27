"""Database connection management."""

import sqlite3
from pathlib import Path

from commitctl.config import DB_PATH


def get_connection(db_path: Path | str | None = None) -> sqlite3.Connection:
    """Get SQLite connection. Creates data dir and schema if needed."""
    path = db_path if db_path is not None else DB_PATH

    if path != ":memory:":
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    _ensure_schema(conn)
    return conn


def _ensure_schema(conn: sqlite3.Connection) -> None:
    """Apply schema if tables don't exist."""
    schema_path = Path(__file__).parent / "schema.sql"
    schema = schema_path.read_text()
    conn.executescript(schema)
    conn.commit()
