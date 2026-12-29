"""Command-line interface for RACI ownership linting."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import LintPolicy
from .fixtures import build_clean_raci_fixture, build_program_raci_fixture
from .linter import lint_raci_matrix, simulate_departure_impact
from .storage import save_report_sqlite


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="raci-lint",
        description="Deterministic RACI ownership, escalation-cycle, and bus-factor linter.",
    )
    parser.add_argument(
        "--fixture",
        choices=["program", "clean"],
        default="program",
        help="Built-in RACI matrix fixture to audit.",
    )
    parser.add_argument(
        "--max-share-pct",
        type=float,
        default=30.0,
        help="Maximum allowed Accountable share percentage per stakeholder.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    parser.add_argument(
        "--sqlite",
        type=Path,
        default=None,
        help="Optional SQLite database path to store run and findings.",
    )
    parser.add_argument(
        "--allow-faults",
        action="store_true",
        help="Return exit code 0 even when blocking RACI errors are found.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.fixture == "clean":
        name, stakeholders, deliverables = build_clean_raci_fixture()
    else:
        name, stakeholders, deliverables = build_program_raci_fixture()

    policy = LintPolicy(max_accountable_share_pct=args.max_share_pct)
    report = lint_raci_matrix(name, stakeholders, deliverables, policy=policy)
    departures = simulate_departure_impact(stakeholders, deliverables)

    if args.sqlite is not None:
        save_report_sqlite(report, args.sqlite, run_id=f"cli-{args.fixture}")

    payload = {
        "program_name": report.program_name,
        "total_deliverables": report.total_deliverables,
        "naive_nonempty_rows_pct": report.naive_nonempty_rows_pct,
        "structurally_valid_rows_pct": report.structurally_valid_rows_pct,
        "blocking_count": report.blocking_count,
        "warning_count": report.warning_count,
        "max_accountable_share_pct": report.max_accountable_share_pct,
        "top_bottleneck_id": report.top_bottleneck_id,
        "top_departure_shock_deliverables": (
            departures[0].total_deliverables_impacted if departures else 0
        ),
        "finding_counts_by_code": report.finding_counts_by_code,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Program: {report.program_name} ({report.total_deliverables} deliverables)")
        print(
            f"Naive non-empty rows: {report.naive_nonempty_rows_pct}% | "
            f"Structurally valid rows: {report.structurally_valid_rows_pct}%"
        )
        print(
            f"Blocking errors: {report.blocking_count} | Warnings: {report.warning_count} | "
            f"Top Accountable share: {report.max_accountable_share_pct}%"
        )
        for f in report.findings:
            print(f"  [{f.severity}] {f.code} ({f.deliverable_id}): {f.message}")

    if report.blocking_count > 0 and not args.allow_faults:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
