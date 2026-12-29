"""Experiment 2: Single-stakeholder departure shock (program vs balanced baseline)."""

from __future__ import annotations

import json
from pathlib import Path

from raci_orphan_ownership_lint import (
    build_clean_raci_fixture,
    build_program_raci_fixture,
    simulate_departure_impact,
)


def run_experiment() -> dict[str, object]:
    _, st_prog, dl_prog = build_program_raci_fixture()
    _, st_clean, dl_clean = build_clean_raci_fixture()

    prog_impacts = simulate_departure_impact(st_prog, dl_prog)
    clean_impacts = simulate_departure_impact(st_clean, dl_clean)

    top_prog = prog_impacts[0]
    top_clean = clean_impacts[0]

    result = {
        "experiment": "exp2_bus_factor_departure_shock",
        "program_top_person_id": top_prog.person_id,
        "program_top_orphaned_deliverables": top_prog.total_deliverables_impacted,
        "program_top_impacted_share_pct": top_prog.impacted_share_pct,
        "program_top_accountable_orphaned": top_prog.accountable_orphaned,
        "balanced_top_person_id": top_clean.person_id,
        "balanced_top_orphaned_deliverables": top_clean.total_deliverables_impacted,
        "balanced_top_impacted_share_pct": top_clean.impacted_share_pct,
        "top_five_program_shocks": [
            {
                "person_id": i.person_id,
                "name": i.name,
                "accountable_orphaned": i.accountable_orphaned,
                "responsible_orphaned": i.responsible_orphaned,
                "total_deliverables_impacted": i.total_deliverables_impacted,
                "impacted_share_pct": i.impacted_share_pct,
            }
            for i in prog_impacts[:5]
        ],
    }
    out = Path("docs/experiments/exp2_bus_factor_departure_shock.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))
