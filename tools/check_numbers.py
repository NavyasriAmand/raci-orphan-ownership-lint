"""Verify that every metric in docs/metrics.json appears verbatim in README.md."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    metrics = json.loads((repo / "docs/metrics.json").read_text(encoding="utf-8"))
    readme = (repo / "README.md").read_text(encoding="utf-8")

    expected_patterns: dict[str, list[str]] = {
        "tests_total": [f"{metrics['tests_total']} tests", f"{metrics['tests_total']} property"],
        "coverage_line_pct": [
            f"{metrics['coverage_line_pct']:.2f}%",
            f"{metrics['coverage_line_pct']}%",
        ],
        "covered_statements": [f"{metrics['covered_statements']}/{metrics['total_statements']}"],
        "total_statements": [f"{metrics['covered_statements']}/{metrics['total_statements']}"],
        "total_deliverables": [f"{metrics['total_deliverables']} deliverables"],
        "total_stakeholders": [f"{metrics['total_stakeholders']} stakeholders"],
        "naive_nonempty_rows_pct": [f"{metrics['naive_nonempty_rows_pct']}%"],
        "structurally_valid_rows_pct": [f"{metrics['structurally_valid_rows_pct']}%"],
        "hidden_invalid_rows_pct": [f"{metrics['hidden_invalid_rows_pct']}%"],
        "blocking_count": [f"{metrics['blocking_count']} blocking"],
        "warning_count": [f"{metrics['warning_count']} warnings"],
        "max_accountable_share_pct": [f"{metrics['max_accountable_share_pct']}%"],
        "program_top_orphaned_deliverables": [
            f"{metrics['program_top_orphaned_deliverables']} deliverables"
        ],
        "program_top_impacted_share_pct": [f"{metrics['program_top_impacted_share_pct']}%"],
        "balanced_top_orphaned_deliverables": [
            f"{metrics['balanced_top_orphaned_deliverables']} deliverables"
        ],
        "balanced_top_impacted_share_pct": [f"{metrics['balanced_top_impacted_share_pct']}%"],
        "ws8_deliverables": [f"{metrics['ws8_deliverables']} deliverables"],
        "ws8_unmanaged_blocking": [f"{metrics['ws8_unmanaged_blocking']} blocking"],
        "ws8_unmanaged_top_share_pct": [f"{metrics['ws8_unmanaged_top_share_pct']}%"],
        "ws8_gated_top_share_pct": [f"{metrics['ws8_gated_top_share_pct']}%"],
    }

    errors: list[str] = []
    for key, patterns in expected_patterns.items():
        if not any(pat in readme for pat in patterns):
            errors.append(f"Metric '{key}'={metrics[key]} not matched in README.md ({patterns})")

    required_docs = [
        "README.md",
        "CHANGELOG.md",
        "docs/adr/ADR-001-strict-single-accountable-and-active-owner-rules.md",
        "docs/adr/ADR-002-escalation-graph-cycle-and-security-gate-checks.md",
        "docs/adr/ADR-003-deterministic-departure-shock-and-scope-boundaries.md",
    ]
    for doc in required_docs:
        if not (repo / doc).exists():
            errors.append(f"Missing required document: {doc}")

    if errors:
        print("README number verification FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(
        f"README receipts verified: all {len(expected_patterns)} metrics matched "
        f"and {len(required_docs)} documents exist."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
