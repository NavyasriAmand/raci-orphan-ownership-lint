# ADR-003: Deterministic Departure Shock Analysis and Scope Boundaries

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Approval bottlenecks often go unnoticed until a key director takes leave or rotates off a program.

## Decision
Include a deterministic single-stakeholder departure simulator (`simulate_departure_impact`) that counts how many deliverables lose their sole `A` or sole `R` owner if any active person leaves. Keep the linter strictly offline and zero-dependency using Python stdlib and SQLite.

## Consequences
- Bus-factor exposure is quantified deterministically (e.g., 10 deliverables / 41.7% impacted by a single departure in the enterprise fixture vs 2 deliverables / 25.0% in the balanced baseline).
- External HRIS or Jira API sync is intentionally out of scope and handled by upstream export adapters.
