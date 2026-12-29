"""Deterministic multi-workstream RACI program fixtures."""

from __future__ import annotations

from .models import Deliverable, RaciRole, Stakeholder

R = RaciRole.RESPONSIBLE
A = RaciRole.ACCOUNTABLE
C = RaciRole.CONSULTED
I = RaciRole.INFORMED


def build_program_raci_fixture() -> tuple[str, list[Stakeholder], list[Deliverable]]:
    """Return a 5-workstream, 16-stakeholder, 24-deliverable enterprise launch matrix.

    Every row is non-empty (100% naive completeness), yet structural defects exist:
    missing A, split A, orphan R, departed owner, escalation cycle, broken escalation,
    missing Security C on release gates, and approval bottleneck concentration.
    """
    stakeholders = [
        Stakeholder("vp_eng", "Elena Rostova", "Executive", True, None),
        Stakeholder("dir_plat", "Marcus Vance", "Platform", True, "vp_eng"),
        Stakeholder("dir_ai", "Priya Nair", "AI Engineering", True, "vp_eng"),
        Stakeholder("dir_sec", "David Kim", "Security", True, "vp_eng"),
        Stakeholder("tpm_lead", "Sofia Alvarez", "TPM", True, "dir_plat"),
        Stakeholder("eng_a", "Liam O'Connor", "Backend", True, "dir_plat"),
        Stakeholder("eng_b", "Ananya Rao", "ML Systems", True, "dir_ai"),
        Stakeholder("eng_c", "Noah Brooks", "Data Eng", True, "dir_plat"),
        Stakeholder("sec_eng", "Maya Lin", "Security", True, "dir_sec"),
        Stakeholder("qa_lead", "Omar Hassan", "QA", True, "dir_plat"),
        Stakeholder("ops_lead", "Chloe Bennett", "SRE", True, "dir_plat"),
        Stakeholder("prod_mgr", "Lucas Meyer", "Product", True, "vp_eng"),
        # Escalation cycle pair (mgr_x <-> mgr_y)
        Stakeholder("mgr_x", "Hannah Park", "Integrations", True, "mgr_y"),
        Stakeholder("mgr_y", "Ethan Cole", "Integrations", True, "mgr_x"),
        # Departed stakeholder still referenced in matrix
        Stakeholder("ex_lead", "Jordan Blake", "Legacy Ops", False, "dir_plat"),
        # Escalates to departed stakeholder
        Stakeholder("lead_z", "Tessa Grant", "Analytics", True, "ex_lead"),
    ]

    deliverables = [
        # Platform workstream (6 deliverables)
        Deliverable("PLT-01", "VPC Peering & Private Endpoints", "Platform", True,
                    {"dir_plat": (A,), "eng_a": (R,), "sec_eng": (C,), "tpm_lead": (I,)}),
        Deliverable("PLT-02", "Identity & RBAC Provisioning", "Platform", True,
                    {"dir_plat": (A,), "eng_a": (R,), "tpm_lead": (I,)}),  # Missing Security C
        Deliverable("PLT-03", "Terraform State Lock Migration", "Platform", False,
                    {"dir_plat": (A,), "eng_a": (R,), "ops_lead": (C,)}),
        Deliverable("PLT-04", "Disaster Recovery Runbook", "Platform", True,
                    {"dir_plat": (A,), "ops_lead": (R,), "sec_eng": (C,)}),
        Deliverable("PLT-05", "Container Registry Signing", "Platform", True,
                    {"dir_plat": (A,), "ops_lead": (R,), "sec_eng": (C,)}),
        Deliverable("PLT-06", "Cost Tagging Enforcement", "Platform", False,
                    {"dir_plat": (A,), "eng_c": (R,), "tpm_lead": (I,)}),
        # AI Foundry workstream (5 deliverables)
        Deliverable("AIF-01", "Prompt Safety Eval Harness", "AI Foundry", True,
                    {"dir_ai": (A,), "eng_b": (R,), "sec_eng": (C,), "prod_mgr": (I,)}),
        Deliverable("AIF-02", "Model Quota Failover Routing", "AI Foundry", True,
                    {"dir_ai": (A,), "dir_plat": (A,), "eng_b": (R,), "sec_eng": (C,)}),  # Split A
        Deliverable("AIF-03", "Copilot Grounding Index Refresh", "AI Foundry", False,
                    {"dir_plat": (A,), "eng_b": (R,), "eng_c": (C,)}),
        Deliverable("AIF-04", "Token Telemetry Pipeline", "AI Foundry", False,
                    {"eng_b": (R,), "tpm_lead": (C,), "prod_mgr": (I,)}),  # No A
        Deliverable("AIF-05", "Red-Team Sign-Off Package", "AI Foundry", True,
                    {"dir_ai": (A,), "eng_b": (R,), "qa_lead": (C,)}),  # Missing Security C
        # Data & Analytics workstream (5 deliverables)
        Deliverable("DAT-01", "KPI Reconciliation SQL Views", "Data", False,
                    {"dir_plat": (A,), "eng_c": (R,), "prod_mgr": (C,)}),
        Deliverable("DAT-02", "Executive Power BI Semantic Model", "Data", True,
                    {"lead_z": (A,), "eng_c": (R,), "sec_eng": (C,)}),  # Broken escalation
        Deliverable("DAT-03", "PII Masking Policy Audit", "Data", True,
                    {"dir_sec": (A,), "sec_eng": (R,), "eng_c": (C,)}),
        Deliverable("DAT-04", "Warehouse Backfill Validation", "Data", False,
                    {"dir_plat": (A,), "qa_lead": (C,), "tpm_lead": (I,)}),  # No R
        Deliverable("DAT-05", "SLA Freshness Alerting", "Data", False,
                    {"ex_lead": (A,), "ops_lead": (R,), "tpm_lead": (I,)}),  # Inactive A
        # Integrations workstream (4 deliverables)
        Deliverable("INT-01", "Webhook Retry Idempotency Spec", "Integrations", True,
                    {"mgr_x": (A,), "eng_a": (R,), "sec_eng": (C,)}),  # Circular escalation
        Deliverable("INT-02", "Partner OAuth Secret Rotation", "Integrations", True,
                    {"dir_sec": (A,), "sec_eng": (R,), "eng_a": (C,)}),
        Deliverable("INT-03", "CRM Sync Rate-Limit Guard", "Integrations", False,
                    {"mgr_y": (A,), "eng_a": (R,), "qa_lead": (C,)}),  # Circular escalation
        Deliverable("INT-04", "Audit Log Export Connector", "Integrations", True,
                    {"dir_plat": (A,), "ex_lead": (R,), "sec_eng": (C,)}),  # Inactive R
        # Release Operations workstream (4 deliverables)
        Deliverable("REL-01", "Go-Live Readiness Checklist", "Release Ops", True,
                    {"tpm_lead": (A,), "qa_lead": (R,), "sec_eng": (C,)}),
        Deliverable("REL-02", "Canary Rollback Drill", "Release Ops", True,
                    {"ops_lead": (A,), "qa_lead": (R,), "sec_eng": (C,)}),
        Deliverable("REL-03", "Customer Comms & Release Notes", "Release Ops", False,
                    {"prod_mgr": (A,), "tpm_lead": (R,), "dir_ai": (C,)}),
        Deliverable("REL-04", "Post-Launch Hypercare Roster", "Release Ops", False,
                    {"prod_mgr": (A,), "dir_plat": (A,), "ops_lead": (R,)}),  # Split A
    ]
    return ("Enterprise AI Platform Launch", stakeholders, deliverables)


def build_clean_raci_fixture() -> tuple[str, list[Stakeholder], list[Deliverable]]:
    """Return a balanced, zero-defect 4-workstream RACI matrix."""
    stakeholders = [
        Stakeholder("vp_eng", "Elena Rostova", "Executive", True, None),
        Stakeholder("dir_plat", "Marcus Vance", "Platform", True, "vp_eng"),
        Stakeholder("dir_ai", "Priya Nair", "AI Engineering", True, "vp_eng"),
        Stakeholder("dir_sec", "David Kim", "Security", True, "vp_eng"),
        Stakeholder("dir_ops", "Chloe Bennett", "SRE", True, "vp_eng"),
        Stakeholder("eng_a", "Liam O'Connor", "Backend", True, "dir_plat"),
        Stakeholder("eng_b", "Ananya Rao", "ML Systems", True, "dir_ai"),
        Stakeholder("sec_eng", "Maya Lin", "Security", True, "dir_sec"),
        Stakeholder("qa_lead", "Omar Hassan", "QA", True, "dir_ops"),
    ]
    deliverables = [
        Deliverable("CLN-01", "Network Isolation", "Platform", True,
                    {"dir_plat": (A,), "eng_a": (R,), "sec_eng": (C,)}),
        Deliverable("CLN-02", "CI Pipeline Hardening", "Platform", False,
                    {"dir_plat": (A,), "eng_a": (R,), "qa_lead": (I,)}),
        Deliverable("CLN-03", "Eval Gate Thresholds", "AI Foundry", True,
                    {"dir_ai": (A,), "eng_b": (R,), "sec_eng": (C,)}),
        Deliverable("CLN-04", "Model Telemetry Export", "AI Foundry", False,
                    {"dir_ai": (A,), "eng_b": (R,), "qa_lead": (C,)}),
        Deliverable("CLN-05", "Secret Scanning Gate", "Security", True,
                    {"dir_sec": (A,), "sec_eng": (R,), "eng_a": (C,)}),
        Deliverable("CLN-06", "IAM Least Privilege Review", "Security", True,
                    {"dir_sec": (A,), "sec_eng": (R,), "dir_plat": (I,)}),
        Deliverable("CLN-07", "Canary Rollback Playbook", "Release Ops", True,
                    {"dir_ops": (A,), "qa_lead": (R,), "sec_eng": (C,)}),
        Deliverable("CLN-08", "On-Call Handoff Runbook", "Release Ops", False,
                    {"dir_ops": (A,), "qa_lead": (R,), "eng_a": (I,)}),
    ]
    return ("Balanced Governance Baseline", stakeholders, deliverables)


def generate_scaled_matrix(
    workstreams: int,
    deliverables_per_ws: int = 6,
    unmanaged_drift: bool = True,
) -> tuple[str, list[Stakeholder], list[Deliverable]]:
    """Generate deterministic matrices across program sizes for scale experiments."""
    stakeholders = [Stakeholder("exec_0", "Program Sponsor", "Executive", True, None)]
    stakeholders.append(Stakeholder("sec_0", "Security Reviewer", "Security", True, "exec_0"))
    for w_idx in range(workstreams):
        stakeholders.append(
            Stakeholder(f"lead_{w_idx}", f"Lead {w_idx}", f"WS-{w_idx}", True, "exec_0")
        )
        stakeholders.append(
            Stakeholder(f"eng_{w_idx}", f"Engineer {w_idx}", f"WS-{w_idx}", True, f"lead_{w_idx}")
        )
    if unmanaged_drift:
        stakeholders.append(Stakeholder("departed_0", "Former Lead", "Legacy", False, "exec_0"))

    deliverables: list[Deliverable] = []
    for w_idx in range(workstreams):
        ws_name = f"Workstream-{w_idx + 1}"
        for d_idx in range(deliverables_per_ws):
            did = f"W{w_idx + 1}-D{d_idx + 1:02d}"
            is_gate = d_idx % 2 == 0
            acc_owner = "lead_0" if (unmanaged_drift and d_idx in {0, 1}) else f"lead_{w_idx}"
            assigns: dict[str, tuple[RaciRole, ...]] = {
                acc_owner: (A,),
                f"eng_{w_idx}": (R,),
            }
            if is_gate and not (unmanaged_drift and d_idx == 2):
                assigns["sec_0"] = (C,)
            if unmanaged_drift and d_idx == 4 and w_idx % 2 == 1:
                assigns = {f"eng_{w_idx}": (R,), "sec_0": (I,)}  # No A drift
            if unmanaged_drift and d_idx == 5 and w_idx == workstreams - 1:
                assigns = {"departed_0": (A,), f"eng_{w_idx}": (R,)}  # Inactive owner
            deliverables.append(Deliverable(did, f"Deliverable {did}", ws_name, is_gate, assigns))

    label = f"Scaled-{workstreams}WS-{'Unmanaged' if unmanaged_drift else 'Gated'}"
    return (label, stakeholders, deliverables)
