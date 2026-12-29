CREATE VIEW IF NOT EXISTS v_blocking_findings_by_workstream AS
SELECT
    run_id,
    workstream,
    COUNT(*) AS blocking_count
FROM raci_findings
WHERE severity = 'ERROR'
GROUP BY run_id, workstream;

CREATE VIEW IF NOT EXISTS v_finding_code_summary AS
SELECT
    run_id,
    code,
    severity,
    COUNT(*) AS occurrence_count
FROM raci_findings
GROUP BY run_id, code, severity;
