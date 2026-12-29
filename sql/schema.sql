CREATE TABLE IF NOT EXISTS raci_runs (
    run_id TEXT PRIMARY KEY,
    program_name TEXT NOT NULL,
    total_deliverables INTEGER NOT NULL,
    blocking_findings INTEGER NOT NULL,
    warning_findings INTEGER NOT NULL,
    max_accountable_share_pct REAL NOT NULL,
    created_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS raci_findings (
    finding_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    code TEXT NOT NULL,
    severity TEXT NOT NULL,
    deliverable_id TEXT NOT NULL,
    workstream TEXT NOT NULL,
    message TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES raci_runs(run_id)
);
