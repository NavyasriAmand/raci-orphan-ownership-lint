# ADR-002: Escalation Graph Cycle Detection and Security Gate Engagement

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Even when a deliverable has a single active Accountable owner, escalations stall when `escalates_to` links form a cycle or point to an inactive sponsor. During initial testing, release gates owned directly by Security (`A`/`R`) also triggered false-positive `MISSING_SECURITY_CONSULTED` warnings when Security was not separately listed as `C`.

## Decision
1. Traverse every active Accountable owner's `escalates_to` chain with cycle detection, active-node checks, and a configurable `max_escalation_hops` ceiling.
2. Count an active Security stakeholder holding `A`, `R`, or `C` on a release gate as valid Security gate engagement.

## Consequences
- Escalation loops (`CIRCULAR_ESCALATION`) and dead-end chains (`BROKEN_ESCALATION`) fail fast as blocking errors.
- Security-owned deliverables no longer produce redundant self-consultation warnings.
