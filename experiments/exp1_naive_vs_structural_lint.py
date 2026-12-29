"""Experiment 1: Naive non-empty row check vs structural RACI linting."""

from __future__ import annotations

import json
from pathlib import Path

from raci_orphan_ownership_lint import build_program_raci_fixture, lint_raci_matrix


def run_experiment() -> dict[str, object]:
    name, stakeholders, deliverables = build_program_raci_fixture()
    report = lint_raci_matrix(name, stakeholders, deliverables)
    result = {
        "experiment": "exp1_naive_vs_structural_lint",
        "program_name": report.program_name,
        "total_deliverables": report.total_deliverables,
        "total_stakeholders": report.total_stakeholders,
        "naive_nonempty_rows_pct": report.naive_nonempty_rows_pct,
        "structurally_valid_rows_pct": report.structurally_valid_rows_pct,
        "hidden_invalid_rows_pct": round(
            report.naive_nonempty_rows_pct - report.structurally_valid_rows_pct, 1
        ),
        "blocking_count": report.blocking_count,
        "warning_count": report.warning_count,
        "max_accountable_share_pct": report.max_accountable_share_pct,
        "top_bottleneck_id": report.top_bottleneck_id,
        "finding_counts_by_code": report.finding_counts_by_code,
    }
    out = Path("docs/experiments/exp1_naive_vs_structural_lint.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))
