"""Parametric invariant tests across matrix sizes, policies, and escalation topologies."""

from __future__ import annotations

import unittest

from raci_orphan_ownership_lint import (
    Deliverable,
    LintPolicy,
    RaciRole,
    Stakeholder,
    generate_scaled_matrix,
    lint_raci_matrix,
)


class TestRaciInvariants(unittest.TestCase):
    def test_finding_code_counts_always_sum_to_total_findings(self) -> None:
        for ws in range(3, 9):
            for drift in (True, False):
                name, st, dl = generate_scaled_matrix(ws, 6, unmanaged_drift=drift)
                rep = lint_raci_matrix(name, st, dl)
                self.assertEqual(sum(rep.finding_counts_by_code.values()), len(rep.findings))
                self.assertEqual(rep.blocking_count + rep.warning_count, len(rep.findings))

    def test_unmanaged_drift_always_exceeds_gated_defects(self) -> None:
        for ws in range(3, 9):
            n_u, st_u, dl_u = generate_scaled_matrix(ws, 6, unmanaged_drift=True)
            n_g, st_g, dl_g = generate_scaled_matrix(ws, 6, unmanaged_drift=False)
            rep_u = lint_raci_matrix(n_u, st_u, dl_u)
            rep_g = lint_raci_matrix(n_g, st_g, dl_g, LintPolicy(max_accountable_share_pct=40.0))
            self.assertGreater(rep_u.blocking_count, rep_g.blocking_count)
            self.assertGreater(rep_u.max_accountable_share_pct, rep_g.max_accountable_share_pct)

    def test_valid_rows_percentage_never_exceeds_naive_nonempty_percentage(self) -> None:
        for ws in range(3, 9):
            name, st, dl = generate_scaled_matrix(ws, 6, unmanaged_drift=True)
            rep = lint_raci_matrix(name, st, dl)
            self.assertLessEqual(rep.structurally_valid_rows_pct, rep.naive_nonempty_rows_pct)

    def test_multi_hop_escalation_depth_boundary(self) -> None:
        for depth in range(1, 7):
            stakeholders = [Stakeholder("p0", "Exec", "Exec", True, None)]
            for idx in range(1, depth + 1):
                stakeholders.append(
                    Stakeholder(f"p{idx}", f"Mgr {idx}", "Eng", True, f"p{idx - 1}")
                )
            deliverables = [
                Deliverable(
                    "D1",
                    "Task",
                    "Core",
                    False,
                    {f"p{depth}": (RaciRole.ACCOUNTABLE, RaciRole.RESPONSIBLE)},
                )
            ]
            rep = lint_raci_matrix(
                f"Depth-{depth}",
                stakeholders,
                deliverables,
                LintPolicy(max_accountable_share_pct=100.0, max_escalation_hops=4),
            )
            if depth <= 4:
                self.assertEqual(rep.blocking_count, 0)
            else:
                self.assertIn("BROKEN_ESCALATION", rep.finding_counts_by_code)


if __name__ == "__main__":
    unittest.main()
