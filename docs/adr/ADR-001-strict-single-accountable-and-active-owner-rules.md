# ADR-001: Strict Single-Accountable and Active-Owner Rules

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Cross-functional program spreadsheets frequently appear 100% populated while hiding split accountability (two directors listed as Accountable), missing execution owners (zero Responsible), or assignments pointing to departed leads.

## Decision
Enforce strict structural invariants on every deliverable row:
1. Exactly one Accountable (`A`) stakeholder (`NO_ACCOUNTABLE` and `MULTI_ACCOUNTABLE` are blocking `ERROR`s).
2. At least one Responsible (`R`) stakeholder (`NO_RESPONSIBLE` is a blocking `ERROR`).
3. Every `A` or `R` owner must exist in the roster and have `active=True` (`UNKNOWN_STAKEHOLDER` and `INACTIVE_OWNER` are blocking `ERROR`s).

## Consequences
- Teams can no longer pass governance reviews with "every row has a name" checks.
- Any roster offboarding immediately surfaces orphaned deliverables on the next CI run.
