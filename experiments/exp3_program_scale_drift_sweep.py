"""Experiment 3: Unmanaged RACI drift vs lint-gated governance across 3 to 8 workstreams."""

from __future__ import annotations

import json
from pathlib import Path

from raci_orphan_ownership_lint import LintPolicy, generate_scaled_matrix, lint_raci_matrix


def run_experiment() -> dict[str, object]:
    rows = []
    for ws in range(3, 9):
        n_u, st_u, dl_u = generate_scaled_matrix(ws, 6, unmanaged_drift=True)
        n_g, st_g, dl_g = generate_scaled_matrix(ws, 6, unmanaged_drift=False)
        rep_u = lint_raci_matrix(n_u, st_u, dl_u)
        rep_g = lint_raci_matrix(n_g, st_g, dl_g, LintPolicy(max_accountable_share_pct=40.0))
        rows.append(
            {
                "workstreams": ws,
                "deliverables": len(dl_u),
                "unmanaged_blocking": rep_u.blocking_count,
                "unmanaged_warnings": rep_u.warning_count,
                "unmanaged_valid_rows_pct": rep_u.structurally_valid_rows_pct,
                "unmanaged_top_share_pct": rep_u.max_accountable_share_pct,
                "gated_blocking": rep_g.blocking_count,
                "gated_valid_rows_pct": rep_g.structurally_valid_rows_pct,
                "gated_top_share_pct": rep_g.max_accountable_share_pct,
            }
        )

    ws8 = rows[-1]
    result = {
        "experiment": "exp3_program_scale_drift_sweep",
        "workstream_min": 3,
        "workstream_max": 8,
        "ws8_deliverables": ws8["deliverables"],
        "ws8_unmanaged_blocking": ws8["unmanaged_blocking"],
        "ws8_unmanaged_top_share_pct": ws8["unmanaged_top_share_pct"],
        "ws8_gated_top_share_pct": ws8["gated_top_share_pct"],
        "sweep": rows,
    }
    out = Path("docs/experiments/exp3_program_scale_drift_sweep.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))
