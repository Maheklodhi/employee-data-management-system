"""MySQL connection and bootstrap helpers."""

import logging
from pathlib import Path

import mysql.connector

from config.settings import DB_CONFIG

logger = logging.getLogger(__name__)

_THIS_DIR = Path(__file__).resolve().parent


def get_connection():
    """Open a connection to the configured employee database."""
    conn = mysql.connector.connect(**DB_CONFIG)
    logger.debug("Connected to %s:%s/%s",
                 DB_CONFIG["host"], DB_CONFIG["port"], DB_CONFIG["database"])
    return conn


def _connect_without_database():
    """Connect to the server (no database selected) for bootstrap DDL."""
    params = {k: v for k, v in DB_CONFIG.items() if k != "database"}
    return mysql.connector.connect(**params)


def _execute_sql_file(conn, path: Path):
    """Execute a .sql file that is delimited by ';' and may contain
    '--' comment lines. Idempotent by design (IF NOT EXISTS / guards).

    Comment lines are removed BEFORE splitting on ';' so that a semicolon
    inside a comment can never corrupt a statement.
    """
    raw = path.read_text(encoding="utf-8")
    kept = [line for line in raw.splitlines() if not line.lstrip().startswith("--")]
    statements = [chunk.strip() for chunk in "\n".join(kept).split(";")]
    statements = [s + ";" for s in statements if s]
    with conn.cursor() as cur:
        for stmt in statements:
            cur.execute(stmt)
    conn.commit()
    logger.info("Executed %d statement(s) from %s", len(statements), path.name)


def load_schema():
    """Create the database + all tables (idempotent)."""
    root = _connect_without_database()
    try:
        _execute_sql_file(root, _THIS_DIR / "schema.sql")
    finally:
        root.close()
    logger.info("Schema is up to date in '%s'.", DB_CONFIG["database"])


def load_seed_data():
    """Insert demo data; skipped entirely when any employees already exist."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM employees")
            if cur.fetchone()[0] > 0:
                logger.info("employees already present; skipping seed data.")
                return
            # Seed file is plain INSERTs; run as one batch.
            seed_sql = (_THIS_DIR / "seed.sql").read_text(encoding="utf-8")
            for stmt in seed_sql.split(";"):
                s = stmt.strip()
                if s:
                    cur.execute(s)
            conn.commit()
        logger.info("Seed data loaded (departments, employees, history, reviews).")
    finally:
        conn.close()


def setup_database():
    """Full bootstrap: schema + guarded seed data."""
    load_schema()
    load_seed_data()
