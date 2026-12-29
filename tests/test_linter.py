"""Property-named unit tests for RACI structural linting and escalation tracing."""

from __future__ import annotations

import unittest

from raci_orphan_ownership_lint import (
    Deliverable,
    LintPolicy,
    RaciRole,
    Stakeholder,
    build_clean_raci_fixture,
    build_program_raci_fixture,
    compute_accountable_concentration,
    lint_raci_matrix,
    trace_escalation_chain,
)

R = RaciRole.RESPONSIBLE
A = RaciRole.ACCOUNTABLE
C = RaciRole.CONSULTED
I = RaciRole.INFORMED


class TestRaciLinter(unittest.TestCase):
    def test_clean_fixture_passes_with_zero_findings(self) -> None:
        name, stakeholders, deliverables = build_clean_raci_fixture()
        report = lint_raci_matrix(name, stakeholders, deliverables)
        self.assertEqual(report.blocking_count, 0)
        self.assertEqual(report.warning_count, 0)
        self.assertEqual(report.structurally_valid_rows_pct, 100.0)
        self.assertEqual(report.naive_nonempty_rows_pct, 100.0)

    def test_program_fixture_exposes_naive_completeness_gap(self) -> None:
        name, stakeholders, deliverables = build_program_raci_fixture()
        report = lint_raci_matrix(name, stakeholders, deliverables)
        self.assertEqual(report.naive_nonempty_rows_pct, 100.0)
        self.assertLess(report.structurally_valid_rows_pct, 75.0)
        self.assertGreater(report.blocking_count, 5)
        self.assertIn("NO_ACCOUNTABLE", report.finding_counts_by_code)
        self.assertIn("MULTI_ACCOUNTABLE", report.finding_counts_by_code)
        self.assertIn("NO_RESPONSIBLE", report.finding_counts_by_code)
        self.assertIn("INACTIVE_OWNER", report.finding_counts_by_code)
        self.assertIn("CIRCULAR_ESCALATION", report.finding_counts_by_code)
        self.assertIn("BROKEN_ESCALATION", report.finding_counts_by_code)
        self.assertIn("SINGLE_POINT_OVERLOAD", report.finding_counts_by_code)
        self.assertIn("MISSING_SECURITY_CONSULTED", report.finding_counts_by_code)

    def test_empty_deliverables_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            lint_raci_matrix("Empty", [], [])

    def test_unknown_stakeholder_triggers_blocking_error(self) -> None:
        stakeholders = [Stakeholder("a1", "Alice", "Eng", True, None)]
        deliverables = [
            Deliverable("D1", "Spec", "Core", False, {"a1": (A,), "ghost": (R,)})
        ]
        report = lint_raci_matrix("UnknownTest", stakeholders, deliverables)
        self.assertIn("UNKNOWN_STAKEHOLDER", report.finding_counts_by_code)
        self.assertIn("NO_RESPONSIBLE", report.finding_counts_by_code)

    def test_trace_escalation_chain_detects_ok_cycle_inactive_unknown_and_depth(self) -> None:
        roster = {
            "root": Stakeholder("root", "Root", "Exec", True, None),
            "mid": Stakeholder("mid", "Mid", "Eng", True, "root"),
            "leaf": Stakeholder("leaf", "Leaf", "Eng", True, "mid"),
            "c1": Stakeholder("c1", "C1", "Eng", True, "c2"),
            "c2": Stakeholder("c2", "C2", "Eng", True, "c1"),
            "dead": Stakeholder("dead", "Dead", "Ops", False, "root"),
            "to_dead": Stakeholder("to_dead", "ToDead", "Ops", True, "dead"),
            "to_missing": Stakeholder("to_missing", "ToMissing", "Ops", True, "nope"),
        }
        self.assertEqual(trace_escalation_chain("leaf", roster, max_hops=5)[0], "OK")
        self.assertEqual(trace_escalation_chain("leaf", roster, max_hops=1)[0], "TOO_DEEP")
        self.assertEqual(trace_escalation_chain("c1", roster)[0], "CYCLE")
        self.assertEqual(trace_escalation_chain("to_dead", roster)[0], "INACTIVE_NODE")
        self.assertEqual(trace_escalation_chain("to_missing", roster)[0], "UNKNOWN_NODE")

    def test_concentration_on_empty_returns_zero_and_none(self) -> None:
        counts, share, top_id = compute_accountable_concentration([])
        self.assertEqual(counts, {})
        self.assertEqual(share, 0.0)
        self.assertIsNone(top_id)

    def test_policy_validation_rejects_invalid_thresholds(self) -> None:
        with self.assertRaises(ValueError):
            LintPolicy(max_accountable_share_pct=0.0)
        with self.assertRaises(ValueError):
            LintPolicy(max_accountable_share_pct=120.0)
        with self.assertRaises(ValueError):
            LintPolicy(max_accountable_count=0)
        with self.assertRaises(ValueError):
            LintPolicy(max_escalation_hops=0)

    def test_security_consulted_check_can_be_disabled_via_policy(self) -> None:
        stakeholders = [
            Stakeholder("a1", "Alice", "Eng", True, None),
            Stakeholder("r1", "Bob", "Eng", True, "a1"),
        ]
        deliverables = [
            Deliverable("G1", "Launch Gate", "Core", True, {"a1": (A,), "r1": (R,)})
        ]
        strict = lint_raci_matrix(
            "Strict", stakeholders, deliverables, LintPolicy(max_accountable_share_pct=100.0)
        )
        relaxed = lint_raci_matrix(
            "Relaxed",
            stakeholders,
            deliverables,
            LintPolicy(max_accountable_share_pct=100.0, require_security_consulted_on_gates=False),
        )
        self.assertEqual(strict.warning_count, 1)
        self.assertEqual(relaxed.warning_count, 0)


if __name__ == "__main__":
    unittest.main()
