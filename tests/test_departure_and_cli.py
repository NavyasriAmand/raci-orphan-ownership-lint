"""Tests for bus-factor departure simulation, SQLite storage, and CLI exit codes."""

from __future__ import annotations

import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from raci_orphan_ownership_lint import (
    Deliverable,
    LintPolicy,
    RaciRole,
    Stakeholder,
    build_clean_raci_fixture,
    build_program_raci_fixture,
    generate_scaled_matrix,
    lint_raci_matrix,
    simulate_departure_impact,
)
from raci_orphan_ownership_lint.cli import main as cli_main
from raci_orphan_ownership_lint.storage import save_report_sqlite


class TestDepartureStorageAndCli(unittest.TestCase):
    def test_departure_shock_identifies_top_bottleneck_on_program_fixture(self) -> None:
        _, stakeholders, deliverables = build_program_raci_fixture()
        impacts = simulate_departure_impact(stakeholders, deliverables)
        self.assertEqual(impacts[0].person_id, "dir_plat")
        self.assertGreaterEqual(impacts[0].accountable_orphaned, 8)

    def test_departure_shock_on_empty_deliverables_raises(self) -> None:
        with self.assertRaises(ValueError):
            simulate_departure_impact([], [])

    def test_departure_shock_skips_inactive_stakeholders(self) -> None:
        _, stakeholders, deliverables = build_program_raci_fixture()
        ids = {imp.person_id for imp in simulate_departure_impact(stakeholders, deliverables)}
        self.assertNotIn("ex_lead", ids)

    def test_shared_responsible_owner_prevents_orphan_on_single_departure(self) -> None:
        stakeholders = [
            Stakeholder("a1", "Alice", "Eng", True, None),
            Stakeholder("r1", "Bob", "Eng", True, "a1"),
            Stakeholder("r2", "Cara", "Eng", True, "a1"),
        ]
        deliverables = [
            Deliverable(
                "D1",
                "Dual-R Task",
                "Core",
                False,
                {
                    "a1": (RaciRole.ACCOUNTABLE,),
                    "r1": (RaciRole.RESPONSIBLE,),
                    "r2": (RaciRole.RESPONSIBLE,),
                },
            )
        ]
        impacts = {i.person_id: i for i in simulate_departure_impact(stakeholders, deliverables)}
        self.assertEqual(impacts["r1"].responsible_orphaned, 0)
        self.assertEqual(impacts["a1"].accountable_orphaned, 1)

    def test_sqlite_storage_creates_tables_and_views(self) -> None:
        name, stakeholders, deliverables = build_program_raci_fixture()
        report = lint_raci_matrix(name, stakeholders, deliverables)
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "audit.db"
            save_report_sqlite(report, db_path, run_id="run-1")
            with sqlite3.connect(db_path) as conn:
                run_row = conn.execute(
                    "SELECT blocking_findings, warning_findings FROM raci_runs WHERE run_id='run-1'"
                ).fetchone()
                view_rows = conn.execute(
                    "SELECT workstream, blocking_count FROM v_blocking_findings_by_workstream"
                ).fetchall()
                code_rows = conn.execute(
                    "SELECT code, occurrence_count FROM v_finding_code_summary"
                ).fetchall()
            self.assertEqual(run_row, (report.blocking_count, report.warning_count))
            self.assertGreater(len(view_rows), 0)
            self.assertGreater(len(code_rows), 0)

    def test_cli_returns_2_on_program_fixture_and_0_on_allow_faults_or_clean(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code_strict = cli_main(["--fixture", "program"])
        self.assertEqual(code_strict, 2)
        self.assertIn("Blocking errors:", buf.getvalue())

        buf_json = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "cli.db"
            with redirect_stdout(buf_json):
                code_allow = cli_main(
                    ["--fixture", "program", "--json", "--allow-faults", "--sqlite", str(db_path)]
                )
            self.assertEqual(code_allow, 0)
            parsed = json.loads(buf_json.getvalue())
            self.assertEqual(parsed["total_deliverables"], 24)
            self.assertTrue(db_path.exists())

        buf_clean = io.StringIO()
        with redirect_stdout(buf_clean):
            code_clean = cli_main(["--fixture", "clean", "--json"])
        self.assertEqual(code_clean, 0)
        self.assertEqual(json.loads(buf_clean.getvalue())["blocking_count"], 0)

    def test_scaled_matrix_generator_gated_has_zero_blocking_errors(self) -> None:
        for ws in (3, 5, 8):
            name, st, dl = generate_scaled_matrix(ws, deliverables_per_ws=6, unmanaged_drift=False)
            rep = lint_raci_matrix(name, st, dl, LintPolicy(max_accountable_share_pct=40.0))
            self.assertEqual(rep.blocking_count, 0)
            self.assertEqual(rep.warning_count, 0)


if __name__ == "__main__":
    unittest.main()
