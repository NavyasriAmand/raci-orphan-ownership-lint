"""Typed data models for RACI ownership governance."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class RaciRole(str, Enum):
    """Standard RACI assignment codes."""

    RESPONSIBLE = "R"
    ACCOUNTABLE = "A"
    CONSULTED = "C"
    INFORMED = "I"


@dataclass(frozen=True)
class Stakeholder:
    """Program stakeholder with org role, active status, and escalation target."""

    person_id: str
    name: str
    function: str
    active: bool = True
    escalates_to: str | None = None


@dataclass(frozen=True)
class Deliverable:
    """Cross-functional program deliverable tracked in a RACI matrix."""

    deliverable_id: str
    title: str
    workstream: str
    is_release_gate: bool
    assignments: dict[str, tuple[RaciRole, ...]] = field(default_factory=dict)


@dataclass(frozen=True)
class LintFinding:
    """Single deterministic RACI governance defect."""

    code: str
    severity: str
    deliverable_id: str
    workstream: str
    message: str


@dataclass(frozen=True)
class DepartureImpact:
    """Impact of removing a single stakeholder from active program ownership."""

    person_id: str
    name: str
    accountable_orphaned: int
    responsible_orphaned: int
    total_deliverables_impacted: int
    impacted_share_pct: float


@dataclass(frozen=True)
class LintReport:
    """Complete audit summary for a program RACI matrix."""

    program_name: str
    total_deliverables: int
    total_stakeholders: int
    naive_nonempty_rows_pct: float
    structurally_valid_rows_pct: float
    blocking_count: int
    warning_count: int
    max_accountable_share_pct: float
    top_bottleneck_id: str | None
    findings: tuple[LintFinding, ...]
    finding_counts_by_code: dict[str, int]
