"""Aggregate verified test, coverage, and experiment receipts into docs/metrics.json."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    cov = json.loads((repo / "coverage.json").read_text(encoding="utf-8"))
    junit = ET.parse(repo / "junit.xml").getroot()
    exp1 = json.loads(
        (repo / "docs/experiments/exp1_naive_vs_structural_lint.json").read_text(encoding="utf-8")
    )
    exp2 = json.loads(
        (repo / "docs/experiments/exp2_bus_factor_departure_shock.json").read_text(encoding="utf-8")
    )
    exp3 = json.loads(
        (repo / "docs/experiments/exp3_program_scale_drift_sweep.json").read_text(encoding="utf-8")
    )

    metrics = {
        "tests_total": int(junit.attrib["tests"]),
        "coverage_line_pct": float(cov["totals"]["percent_covered"]),
        "covered_statements": int(cov["totals"]["covered_lines"]),
        "total_statements": int(cov["totals"]["num_statements"]),
        "total_deliverables": int(exp1["total_deliverables"]),
        "total_stakeholders": int(exp1["total_stakeholders"]),
        "naive_nonempty_rows_pct": float(exp1["naive_nonempty_rows_pct"]),
        "structurally_valid_rows_pct": float(exp1["structurally_valid_rows_pct"]),
        "hidden_invalid_rows_pct": float(exp1["hidden_invalid_rows_pct"]),
        "blocking_count": int(exp1["blocking_count"]),
        "warning_count": int(exp1["warning_count"]),
        "max_accountable_share_pct": float(exp1["max_accountable_share_pct"]),
        "program_top_orphaned_deliverables": int(exp2["program_top_orphaned_deliverables"]),
        "program_top_impacted_share_pct": float(exp2["program_top_impacted_share_pct"]),
        "balanced_top_orphaned_deliverables": int(exp2["balanced_top_orphaned_deliverables"]),
        "balanced_top_impacted_share_pct": float(exp2["balanced_top_impacted_share_pct"]),
        "ws8_deliverables": int(exp3["ws8_deliverables"]),
        "ws8_unmanaged_blocking": int(exp3["ws8_unmanaged_blocking"]),
        "ws8_unmanaged_top_share_pct": float(exp3["ws8_unmanaged_top_share_pct"]),
        "ws8_gated_top_share_pct": float(exp3["ws8_gated_top_share_pct"]),
    }
    (repo / "docs/metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(metrics)} verified metrics to docs/metrics.json.")


if __name__ == "__main__":
    main()
