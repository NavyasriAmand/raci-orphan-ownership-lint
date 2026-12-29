"""Policy thresholds for RACI ownership linting."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LintPolicy:
    """Governance thresholds applied during RACI matrix validation."""

    max_accountable_share_pct: float = 30.0
    max_accountable_count: int = 7
    require_security_consulted_on_gates: bool = True
    max_escalation_hops: int = 5

    def __post_init__(self) -> None:
        if not (0.0 < self.max_accountable_share_pct <= 100.0):
            raise ValueError("max_accountable_share_pct must be in (0, 100]")
        if self.max_accountable_count < 1:
            raise ValueError("max_accountable_count must be >= 1")
        if self.max_escalation_hops < 1:
            raise ValueError("max_escalation_hops must be >= 1")
