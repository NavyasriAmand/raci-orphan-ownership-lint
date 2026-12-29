"""Deterministic RACI ownership, escalation-cycle, and bus-factor linter."""

from .config import LintPolicy
from .fixtures import build_clean_raci_fixture, build_program_raci_fixture, generate_scaled_matrix
from .linter import (
    compute_accountable_concentration,
    lint_raci_matrix,
    simulate_departure_impact,
    trace_escalation_chain,
)
from .models import (
    Deliverable,
    DepartureImpact,
    LintFinding,
    LintReport,
    RaciRole,
    Stakeholder,
)

__all__ = [
    "Deliverable",
    "DepartureImpact",
    "LintFinding",
    "LintPolicy",
    "LintReport",
    "RaciRole",
    "Stakeholder",
    "build_clean_raci_fixture",
    "build_program_raci_fixture",
    "compute_accountable_concentration",
    "generate_scaled_matrix",
    "lint_raci_matrix",
    "simulate_departure_impact",
    "trace_escalation_chain",
]
