<p align="center">
  <img src="docs/banner.svg" alt="RACI Orphan Ownership Lint Banner" width="100%" />
</p>

# raci-orphan-ownership-lint

Deterministic RACI ownership, escalation-cycle, and bus-factor linter for multi-workstream delivery programs in zero-dependency Python.

[![CI](https://github.com/NavyasriAmand/raci-orphan-ownership-lint/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/raci-orphan-ownership-lint/actions/workflows/ci.yml)
[![Python 3.11-3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-9D3F42)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-E7A98F)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/docs-GitHub%20Pages-F2CEC0)](https://navyasriamand.github.io/raci-orphan-ownership-lint/)

## The Structural Impossibility

In multi-workstream enterprise launches (4 to 6 concurrent workstreams, 15 to 20 stakeholders), RACI spreadsheets almost always pass visual sign-off because every row has names filled in. A cell-completeness check cannot detect split accountability (two directors both marked `A`), orphaned execution (zero `R`), assignments still pointing to departed leads, escalation loops (`mgr_x -> mgr_y -> mgr_x`), or single-person approval bottlenecks that stall go-live the moment one director goes out of office.

`raci-orphan-ownership-lint` replaces spreadsheet eyeballing with a deterministic structural linter, escalation-graph cycle tracer, and single-stakeholder departure shock simulator that runs completely offline in Python's standard library.

## The Uncomfortable Numbers

Every figure below is machine-checked against `docs/metrics.json` on every CI run via `tools/check_numbers.py`:

| Metric | Verified Value | Source Receipt |
| :--- | :---: | :--- |
| Property-named test suite | **19 tests** (0 failures) | `tools/run_tests.py` |
| Executable line coverage | **100.00%** (189/189 statements) | `coverage.json` |
| Enterprise launch fixture scope | **24 deliverables**, **16 stakeholders** | `exp1_naive_vs_structural_lint.json` |
| Naive non-empty vs structurally valid rows | **100.0%** vs **62.5%** (37.5% hidden invalid) | `exp1_naive_vs_structural_lint.json` |
| Enterprise fixture defects | **9 blocking** errors, **3 warnings** | `exp1_naive_vs_structural_lint.json` |
| Peak Accountable bottleneck share | **50.0%** on a single lead (`dir_plat`) | `exp1_naive_vs_structural_lint.json` |
| Worst single-departure shock (enterprise) | **10 deliverables** (41.7%) orphaned | `exp2_bus_factor_departure_shock.json` |
| Worst single-departure shock (balanced) | **2 deliverables** (25.0%) orphaned | `exp2_bus_factor_departure_shock.json` |
| 8-workstream sweep (48 deliverables) | **5 blocking**; top share **41.7%** unmanaged vs **12.5%** gated | `exp3_program_scale_drift_sweep.json` |

## Quickstart

```bash
# Run full offline verification (hygiene, AST lint, 19 tests + coverage, README receipts)
make verify

# Windows verification
verify.bat

# Audit enterprise launch fixture (exits 2 on blocking defects; add --allow-faults for exit 0)
PYTHONPATH=src python3 -m raci_orphan_ownership_lint.cli --allow-faults

# Emit JSON report and persist audit tables + SQL views to SQLite
PYTHONPATH=src python3 -m raci_orphan_ownership_lint.cli --json --allow-faults --sqlite reports/raci.db

# Audit balanced clean baseline (exits 0 with zero findings)
PYTHONPATH=src python3 -m raci_orphan_ownership_lint.cli --fixture clean --json
```

## Claim 1: 100.0% Non-Empty Rows Hide 37.5% Structurally Invalid Governance

On the 5-workstream Enterprise AI Platform Launch fixture (24 deliverables, 16 stakeholders), every single row contains assigned stakeholders (**100.0%** non-empty). Structural linting proves only **62.5%** of rows satisfy ownership and escalation invariants, uncovering **9 blocking** errors and **3 warnings**:

| Finding Code | Count |
| :--- | :---: |
| `BROKEN_ESCALATION` | 1 |
| `CIRCULAR_ESCALATION` | 2 |
| `INACTIVE_OWNER` | 2 |
| `MISSING_SECURITY_CONSULTED` | 2 |
| `MULTI_ACCOUNTABLE` | 2 |
| `NO_ACCOUNTABLE` | 1 |
| `NO_RESPONSIBLE` | 1 |
| `SINGLE_POINT_OVERLOAD` | 1 |

## Claim 2: A Single Director Departure Orphans 41.7% of Deliverables

Running `simulate_departure_impact` across all active stakeholders exposes bus-factor concentration that row-by-row reviews miss. On the enterprise fixture, losing `dir_plat` immediately orphans **10 deliverables** (**41.7%** of the program), compared to **2 deliverables** (**25.0%**) on the balanced governance baseline:

| Stakeholder | Sole `A` Orphaned | Sole `R` Orphaned | Total Impacted | Program Share |
| :--- | :---: | :---: | :---: | :---: |
| `dir_plat` (Marcus Vance) | 10 | 0 | **10** | **41.7%** |
| `ops_lead` (Chloe Bennett) | 1 | 4 | **5** | **20.8%** |
| `eng_a` (Liam O'Connor) | 0 | 5 | **5** | **20.8%** |
| `eng_b` (Ananya Rao) | 0 | 5 | **5** | **20.8%** |
| `eng_c` (Noah Brooks) | 0 | 3 | **3** | **12.5%** |

## Claim 3: Unmanaged Governance Concentrates Approvals as Workstreams Scale

Sweeping from 3 to 8 workstreams (18 to 48 deliverables) shows that unmanaged RACI matrices accumulate blocking ownership drift and concentrate up to **41.7%** of Accountable approvals on a single lead at 8 workstreams, while lint-gated matrices hold **0** blocking errors and distribute peak share down to **12.5%**:

| Workstreams | Deliverables | Unmanaged Blocking | Unmanaged Valid % | Unmanaged Top Share | Gated Blocking | Gated Valid % | Gated Top Share |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 3 | 18 | 2 | 88.9% | 55.6% | 0 | 100.0% | 33.3% |
| 4 | 24 | 3 | 87.5% | 50.0% | 0 | 100.0% | 25.0% |
| 5 | 30 | 3 | 90.0% | 46.7% | 0 | 100.0% | 20.0% |
| 6 | 36 | 4 | 88.9% | 44.4% | 0 | 100.0% | 16.7% |
| 7 | 42 | 4 | 90.5% | 42.9% | 0 | 100.0% | 14.3% |
| 8 | 48 | 5 | 89.6% | 41.7% | 0 | 100.0% | 12.5% |

## The Bug the Measurement Found

During initial test execution (`v0.1.0`), `build_clean_raci_fixture` failed with 2 unexpected `MISSING_SECURITY_CONSULTED` warnings on Security-owned deliverables (`CLN-05` and `CLN-06`). Because Security stakeholders held `A` and `R` rather than `C`, the original check only inspected `RaciRole.CONSULTED` and flagged Security for not consulting itself. Commit `990cb19` fixed `linter.py` to treat any active Security stakeholder holding `A`, `R`, or `C` on a release gate as valid Security engagement, eliminating false-positive noise without weakening non-Security release gates.

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="RACI Linter Architecture" width="100%" />
</p>

1. **Roster & Matrix Ingestion (`models.py`, `fixtures.py`)**: Models stakeholders (active state, function, `escalates_to` links) and deliverables (`is_release_gate`, per-person RACI tuples).
2. **Structural Linter (`linter.py`)**: Enforces single-Accountable, non-empty Responsible, active-owner, cycle-free escalation chains, Security gate engagement, and bottleneck share thresholds.
3. **Departure Shock Simulator (`linter.py`)**: Computes sole-`A` and sole-`R` orphaning per active stakeholder to rank bus-factor risk.
4. **Gates & SQL Persistence (`cli.py`, `storage.py`, `sql/`)**: Returns deterministic CI exit codes (`2` on blocking errors, `0` on clean or `--allow-faults`) and writes normalized SQLite tables plus summary views (`v_blocking_findings_by_workstream`, `v_finding_code_summary`).

## Evidence & Interactive Explorer

<p align="center">
  <img src="docs/evidence/raci_lint_overview.png" alt="RACI Structural Lint and Bus-Factor Evidence" width="100%" />
</p>

Explore the live editorial dashboard at [GitHub Pages](https://navyasriamand.github.io/raci-orphan-ownership-lint/) (dual-published at `/` and `docs/`).

## What This Cannot Measure

- **Actual execution quality or effort hours**: A structurally valid RACI row confirms unambiguous ownership, not whether the Responsible engineer has sprint capacity to finish on time.
- **Informal shadow approvals**: Off-sheet Slack/Teams sign-offs or undocumented escalation shortcuts are invisible unless captured in the roster and matrix input.
- **Live HRIS directory sync**: Active/departed flags are evaluated deterministically from the supplied snapshot; live Workday/Entra ID sync belongs in an upstream export connector.

## Layout, Exit Codes, and Reproduction

```text
raci-orphan-ownership-lint/
├── src/raci_orphan_ownership_lint/  # config, models, linter, fixtures, storage, cli
├── tests/                           # 19 property-named unit & invariant tests
├── experiments/                     # 3 deterministic governance experiments
├── sql/                             # schema.sql + views.sql for SQLite audit exports
├── tools/                           # hygiene, AST lint, coverage runner, receipt verifier, pages
├── docs/                            # ADRs, metrics.json, SVG diagrams, evidence PNG, Pages
├── Makefile / verify.bat            # cross-platform offline verification entrypoints
└── .github/workflows/ci.yml         # Python 3.11-3.13 CI matrix with coverage summary
```

| CLI Exit Code | Meaning |
| :---: | :--- |
| `0` | Matrix passed with zero blocking `ERROR` findings (or `--allow-faults` supplied). |
| `2` | One or more blocking governance errors detected (`NO_ACCOUNTABLE`, `MULTI_ACCOUNTABLE`, `NO_RESPONSIBLE`, `INACTIVE_OWNER`, `CIRCULAR_ESCALATION`, `BROKEN_ESCALATION`). |

## Tech Stack & Architecture Decisions

| Layer | Choice | Rationale |
| :--- | :--- | :--- |
| Runtime | Python 3.11-3.13 stdlib | Zero third-party runtime dependencies; instant CI execution. |
| Persistence | SQLite + SQL views | Portable single-file audit history queryable by Power BI or BI tools. |
| Verification | AST lint + `trace` coverage + `check_numbers.py` | Prevents README drift and guarantees reproducible receipts. |

- [ADR-001: Strict Single-Accountable and Active-Owner Rules](docs/adr/ADR-001-strict-single-accountable-and-active-owner-rules.md)
- [ADR-002: Escalation Graph Cycle Detection and Security Gate Engagement](docs/adr/ADR-002-escalation-graph-cycle-and-security-gate-checks.md)
- [ADR-003: Deterministic Departure Shock Analysis and Scope Boundaries](docs/adr/ADR-003-deterministic-departure-shock-and-scope-boundaries.md)
- [CHANGELOG.md](CHANGELOG.md)

## The Pivot & Future Work

Next natural integrations without changing the core engine: CSV/Excel RACI ingestion adapters for Smartsheet and Confluence exports, Entra ID/Workday active-roster reconciliation, and automated GitHub PR comments highlighting newly introduced approval bottlenecks before program kickoffs.
