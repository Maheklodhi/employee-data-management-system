"""Executes report builders against MySQL and returns plain data.

Decouples SQL construction (``modules.reports``) from database access so
each side can be tested independently.
"""

import logging
from typing import Dict, List, Optional

import mysql.connector

from database.connection import get_connection
from modules.reports import REPORTS

logger = logging.getLogger(__name__)


class ReportError(Exception):
    """Unknown report name or database failure while building a report."""


def list_reports() -> List[str]:
    """Names of all available reports."""
    return list(REPORTS.keys())


def run_report(name: str, **kwargs) -> Dict:
    """Run one report; returns ``{"columns": [...], "rows": [[...]]}``.

    Only keyword arguments accepted by the specific builder are passed
    through; unknown ones are rejected early with a clear error.
    """
    if name not in REPORTS:
        raise ReportError(
            f"Unknown report '{name}'. Available: {', '.join(list_reports())}"
        )
    builder = REPORTS[name]
    sql, params = builder(**kwargs)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            rows: List[tuple] = cur.fetchall()
            columns = [d[0] for d in cur.description]
    finally:
        conn.close()

    logger.info("Report %r returned %d row(s).", name, len(rows))
    return {"columns": columns, "rows": rows}


def run_all(csv_dir: Optional[str] = None) -> Dict[str, Dict]:
    """Run every report with default settings (optionally CSV-dump them)."""
    results = {name: run_report(name) for name in list_reports()}
    if csv_dir:
        _write_csvs(results, csv_dir)
    return results


def _write_csvs(results: Dict[str, Dict], directory: str) -> None:
    import csv
    import os

    os.makedirs(directory, exist_ok=True)
    for name, data in results.items():
        path = os.path.join(directory, f"{name}.csv")
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(data["columns"])
            writer.writerows(data["rows"])
        logger.info("Wrote %s", path)
