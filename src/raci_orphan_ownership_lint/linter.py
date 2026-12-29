"""Deterministic RACI structural linter, escalation tracer, and bus-factor analyzer."""

from __future__ import annotations

from collections import Counter

from .config import LintPolicy
from .models import Deliverable, DepartureImpact, LintFinding, LintReport, RaciRole, Stakeholder


def trace_escalation_chain(
    start_person_id: str,
    stakeholders: dict[str, Stakeholder],
    max_hops: int = 5,
) -> tuple[str, list[str]]:
    """Follow escalates_to pointers and classify chain health.

    Returns (status, visited_path) where status is one of:
    'OK', 'UNKNOWN_NODE', 'INACTIVE_NODE', 'CYCLE', or 'TOO_DEEP'.
    """
    visited: list[str] = []
    seen: set[str] = set()
    curr: str | None = start_person_id

    while curr is not None:
        if curr in seen:
            visited.append(curr)
            return ("CYCLE", visited)
        if curr not in stakeholders:
            visited.append(curr)
            return ("UNKNOWN_NODE", visited)
        person = stakeholders[curr]
        visited.append(curr)
        seen.add(curr)
        if not person.active:
            return ("INACTIVE_NODE", visited)
        if len(visited) - 1 > max_hops:
            return ("TOO_DEEP", visited)
        curr = person.escalates_to

    return ("OK", visited)


def compute_accountable_concentration(
    deliverables: list[Deliverable],
) -> tuple[dict[str, int], float, str | None]:
    """Count Accountable assignments per stakeholder and compute top share."""
    counts: Counter[str] = Counter()
    for item in deliverables:
        for pid, roles in item.assignments.items():
            if RaciRole.ACCOUNTABLE in roles:
                counts[pid] += 1

    if not deliverables or not counts:
        return (dict(counts), 0.0, None)

    top_id, top_count = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    share_pct = round((top_count / len(deliverables)) * 100.0, 1)
    return (dict(counts), share_pct, top_id)


def lint_raci_matrix(
    program_name: str,
    stakeholders: list[Stakeholder],
    deliverables: list[Deliverable],
    policy: LintPolicy | None = None,
) -> LintReport:
    """Validate every deliverable row, escalation chain, and approval concentration."""
    if not deliverables:
        raise ValueError("deliverables must not be empty")
    active_policy = policy or LintPolicy()

    stakeholder_map = {s.person_id: s for s in stakeholders}
    findings: list[LintFinding] = []
    nonempty_rows = 0
    invalid_deliverables: set[str] = set()

    for item in deliverables:
        if item.assignments:
            nonempty_rows += 1

        accountable_ids: list[str] = []
        responsible_ids: list[str] = []
        consulted_functions: set[str] = set()

        for pid, roles in sorted(item.assignments.items()):
            person = stakeholder_map.get(pid)
            if person is None:
                findings.append(
                    LintFinding(
                        code="UNKNOWN_STAKEHOLDER",
                        severity="ERROR",
                        deliverable_id=item.deliverable_id,
                        workstream=item.workstream,
                        message=f"Assigned person '{pid}' does not exist in roster.",
                    )
                )
                invalid_deliverables.add(item.deliverable_id)
                continue

            if not person.active and (
                RaciRole.ACCOUNTABLE in roles or RaciRole.RESPONSIBLE in roles
            ):
                findings.append(
                    LintFinding(
                        code="INACTIVE_OWNER",
                        severity="ERROR",
                        deliverable_id=item.deliverable_id,
                        workstream=item.workstream,
                        message=f"Inactive stakeholder '{person.name}' holds A/R ownership.",
                    )
                )
                invalid_deliverables.add(item.deliverable_id)

            if RaciRole.ACCOUNTABLE in roles:
                accountable_ids.append(pid)
            if RaciRole.RESPONSIBLE in roles:
                responsible_ids.append(pid)
            if person.active and any(
                role in roles
                for role in (RaciRole.ACCOUNTABLE, RaciRole.RESPONSIBLE, RaciRole.CONSULTED)
            ):
                consulted_functions.add(person.function.lower())

        if len(accountable_ids) == 0:
            findings.append(
                LintFinding(
                    code="NO_ACCOUNTABLE",
                    severity="ERROR",
                    deliverable_id=item.deliverable_id,
                    workstream=item.workstream,
                    message="Deliverable has no Accountable (A) decision owner.",
                )
            )
            invalid_deliverables.add(item.deliverable_id)
        elif len(accountable_ids) > 1:
            findings.append(
                LintFinding(
                    code="MULTI_ACCOUNTABLE",
                    severity="ERROR",
                    deliverable_id=item.deliverable_id,
                    workstream=item.workstream,
                    message=(
                        f"Deliverable has {len(accountable_ids)} Accountable owners "
                        f"({', '.join(accountable_ids)}); exactly 1 is required."
                    ),
                )
            )
            invalid_deliverables.add(item.deliverable_id)

        if len(responsible_ids) == 0:
            findings.append(
                LintFinding(
                    code="NO_RESPONSIBLE",
                    severity="ERROR",
                    deliverable_id=item.deliverable_id,
                    workstream=item.workstream,
                    message="Deliverable has no Responsible (R) execution owner.",
                )
            )
            invalid_deliverables.add(item.deliverable_id)

        for aid in accountable_ids:
            if aid in stakeholder_map and stakeholder_map[aid].active:
                status, path = trace_escalation_chain(
                    aid, stakeholder_map, max_hops=active_policy.max_escalation_hops
                )
                if status == "CYCLE":
                    findings.append(
                        LintFinding(
                            code="CIRCULAR_ESCALATION",
                            severity="ERROR",
                            deliverable_id=item.deliverable_id,
                            workstream=item.workstream,
                            message=f"Escalation loop detected: {' -> '.join(path)}.",
                        )
                    )
                    invalid_deliverables.add(item.deliverable_id)
                elif status in {"UNKNOWN_NODE", "INACTIVE_NODE", "TOO_DEEP"}:
                    findings.append(
                        LintFinding(
                            code="BROKEN_ESCALATION",
                            severity="ERROR",
                            deliverable_id=item.deliverable_id,
                            workstream=item.workstream,
                            message=(
                                f"Escalation chain failed ({status}): "
                                f"{' -> '.join(path)}."
                            ),
                        )
                    )
                    invalid_deliverables.add(item.deliverable_id)

        if (
            active_policy.require_security_consulted_on_gates
            and item.is_release_gate
            and "security" not in consulted_functions
        ):
            findings.append(
                LintFinding(
                    code="MISSING_SECURITY_CONSULTED",
                    severity="WARN",
                    deliverable_id=item.deliverable_id,
                    workstream=item.workstream,
                    message="Release gate lacks an active Security stakeholder in Consulted (C).",
                )
            )

    counts, max_share_pct, top_id = compute_accountable_concentration(deliverables)
    for pid, acc_count in sorted(counts.items()):
        share = round((acc_count / len(deliverables)) * 100.0, 1)
        if share > active_policy.max_accountable_share_pct or (
            acc_count > active_policy.max_accountable_count
        ):
            person_name = stakeholder_map[pid].name if pid in stakeholder_map else pid
            findings.append(
                LintFinding(
                    code="SINGLE_POINT_OVERLOAD",
                    severity="WARN",
                    deliverable_id="PROGRAM",
                    workstream="Governance",
                    message=(
                        f"{person_name} is Accountable on {acc_count}/{len(deliverables)} "
                        f"deliverables ({share}%), exceeding bottleneck threshold."
                    ),
                )
            )

    blocking = sum(1 for f in findings if f.severity == "ERROR")
    warnings = sum(1 for f in findings if f.severity == "WARN")
    by_code = dict(sorted(Counter(f.code for f in findings).items()))
    naive_pct = round((nonempty_rows / len(deliverables)) * 100.0, 1)
    valid_pct = round(
        ((len(deliverables) - len(invalid_deliverables)) / len(deliverables)) * 100.0, 1
    )

    return LintReport(
        program_name=program_name,
        total_deliverables=len(deliverables),
        total_stakeholders=len(stakeholders),
        naive_nonempty_rows_pct=naive_pct,
        structurally_valid_rows_pct=valid_pct,
        blocking_count=blocking,
        warning_count=warnings,
        max_accountable_share_pct=max_share_pct,
        top_bottleneck_id=top_id,
        findings=tuple(findings),
        finding_counts_by_code=by_code,
    )


def simulate_departure_impact(
    stakeholders: list[Stakeholder],
    deliverables: list[Deliverable],
) -> list[DepartureImpact]:
    """Measure single-person departure shock across all active stakeholders."""
    if not deliverables:
        raise ValueError("deliverables must not be empty")

    results: list[DepartureImpact] = []
    total = len(deliverables)

    for person in stakeholders:
        if not person.active:
            continue
        acc_orphaned = 0
        resp_orphaned = 0
        impacted_ids: set[str] = set()

        for item in deliverables:
            roles = item.assignments.get(person.person_id, ())
            if not roles:
                continue
            other_acc = [
                pid
                for pid, r in item.assignments.items()
                if pid != person.person_id and RaciRole.ACCOUNTABLE in r
            ]
            other_resp = [
                pid
                for pid, r in item.assignments.items()
                if pid != person.person_id and RaciRole.RESPONSIBLE in r
            ]
            if RaciRole.ACCOUNTABLE in roles and not other_acc:
                acc_orphaned += 1
                impacted_ids.add(item.deliverable_id)
            if RaciRole.RESPONSIBLE in roles and not other_resp:
                resp_orphaned += 1
                impacted_ids.add(item.deliverable_id)

        results.append(
            DepartureImpact(
                person_id=person.person_id,
                name=person.name,
                accountable_orphaned=acc_orphaned,
                responsible_orphaned=resp_orphaned,
                total_deliverables_impacted=len(impacted_ids),
                impacted_share_pct=round((len(impacted_ids) / total) * 100.0, 1),
            )
        )

    results.sort(
        key=lambda r: (
            -r.total_deliverables_impacted,
            -r.accountable_orphaned,
            r.person_id,
        )
    )
    return results
