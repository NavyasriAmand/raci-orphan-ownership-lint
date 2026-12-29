<p align="center">
  <img src="docs/banner.svg" alt="RACI Orphan Ownership Lint Banner" width="100%" />
</p>

# raci-orphan-ownership-lint

Deterministic RACI ownership, escalation-cycle, and bus-factor linter for multi-workstream delivery programs in zero-dependency Python.

[![CI](https://github.com/NavyasriAmand/raci-orphan-ownership-lint/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/raci-orphan-ownership-lint/actions/workflows/ci.yml)
[![Python 3.11-3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-9D3F42)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-E7A98F)](LICENSE)

## Why This Exists

In multi-workstream programs, RACI spreadsheets routinely look complete because every row contains names. On a realistic 5-workstream enterprise launch (24 deliverables, 16 stakeholders), a naive non-empty row check reports **100.0%** completeness, while structural linting proves only **62.5%** of rows are structurally valid, leaving **37.5%** with hidden governance defects (9 blocking errors and 3 warnings).

## Verified Receipts

All figures below are machine-checked against `docs/metrics.json` on every CI run via `tools/check_numbers.py`:

| Metric | Verified Value | Source |
| :--- | :---: | :--- |
| Property-named test suite | **19 tests** | `tools/run_tests.py` |
| Executable line coverage | **100.00%** (189/189 statements) | `coverage.json` |
| Enterprise fixture scope | **24 deliverables**, **16 stakeholders** | `exp1_naive_vs_structural_lint.json` |
| Naive non-empty vs structurally valid rows | **100.0%** vs **62.5%** (37.5% hidden invalid) | `exp1_naive_vs_structural_lint.json` |
| Enterprise fixture findings | **9 blocking** errors, **3 warnings** | `exp1_naive_vs_structural_lint.json` |
| Peak Accountable bottleneck share | **50.0%** on a single lead (`dir_plat`) | `exp1_naive_vs_structural_lint.json` |
| Worst single-departure shock (program) | **10 deliverables** (41.7%) orphaned | `exp2_bus_factor_departure_shock.json` |
| Worst single-departure shock (balanced) | **2 deliverables** (25.0%) orphaned | `exp2_bus_factor_departure_shock.json` |
| 8-workstream scale sweep (48 deliverables) | **5 blocking** errors; top share **41.7%** unmanaged vs **12.5%** gated | `exp3_program_scale_drift_sweep.json` |

## Evidence Visuals

<p align="center">
  <img src="docs/evidence/raci_lint_overview.png" alt="RACI Structural Lint and Bus-Factor Evidence" width="100%" />
</p>

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="RACI Linter Architecture" width="100%" />
</p>

## Quick Start

```bash
# Run full offline verification (hygiene, AST lint, 19 tests + coverage, receipt check)
make verify

# Windows
verify.bat

# Run CLI against enterprise fixture (returns exit code 2 when blocking errors exist)
PYTHONPATH=src python3 -m raci_orphan_ownership_lint.cli --allow-faults

# Emit JSON report and persist audit tables + views to SQLite
PYTHONPATH=src python3 -m raci_orphan_ownership_lint.cli --json --allow-faults --sqlite reports/raci.db
```

## Architecture Decision Records

- [ADR-001: Strict Single-Accountable and Active-Owner Rules](docs/adr/ADR-001-strict-single-accountable-and-active-owner-rules.md)
- [ADR-002: Escalation Graph Cycle Detection and Security Gate Engagement](docs/adr/ADR-002-escalation-graph-cycle-and-security-gate-checks.md)
- [ADR-003: Deterministic Departure Shock Analysis and Scope Boundaries](docs/adr/ADR-003-deterministic-departure-shock-and-scope-boundaries.md)
