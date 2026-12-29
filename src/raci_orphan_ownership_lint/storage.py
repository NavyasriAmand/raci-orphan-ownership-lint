"""SQLite persistence for RACI lint runs and findings."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .models import LintReport


def save_report_sqlite(report: LintReport, db_path: Path, run_id: str) -> None:
    """Persist a LintReport into SQLite using sql/schema.sql and sql/views.sql."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    repo_root = Path(__file__).resolve().parents[2]
    schema_sql = (repo_root / "sql" / "schema.sql").read_text(encoding="utf-8")
    views_sql = (repo_root / "sql" / "views.sql").read_text(encoding="utf-8")

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        conn.executescript(views_sql)
        conn.execute("DELETE FROM raci_findings WHERE run_id = ?", (run_id,))
        conn.execute("DELETE FROM raci_runs WHERE run_id = ?", (run_id,))
        conn.execute(
            """
            INSERT INTO raci_runs (
                run_id, program_name, total_deliverables, blocking_findings,
                warning_findings, max_accountable_share_pct, created_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                report.program_name,
                report.total_deliverables,
                report.blocking_count,
                report.warning_count,
                report.max_accountable_share_pct,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        conn.executemany(
            """
            INSERT INTO raci_findings (
                run_id, code, severity, deliverable_id, workstream, message
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    run_id,
                    f.code,
                    f.severity,
                    f.deliverable_id,
                    f.workstream,
                    f.message,
                )
                for f in report.findings
            ],
        )
        conn.commit()
