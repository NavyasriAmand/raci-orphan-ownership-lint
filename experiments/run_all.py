"""Run all deterministic RACI governance experiments."""

from __future__ import annotations

from experiments.exp1_naive_vs_structural_lint import run_experiment as run_exp1
from experiments.exp2_bus_factor_departure_shock import run_experiment as run_exp2
from experiments.exp3_program_scale_drift_sweep import run_experiment as run_exp3


def main() -> None:
    run_exp1()
    run_exp2()
    run_exp3()
    print("Completed all 3 RACI governance experiments.")


if __name__ == "__main__":
    main()
