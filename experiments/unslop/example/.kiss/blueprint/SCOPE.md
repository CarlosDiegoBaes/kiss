# Example scope — local job dashboard (illustrative draft)

**Rough prompt:** "make a dashboard where i can see jobs and retry ones that fail"

**Objective:** one local operator can submit a predefined demonstration job, see its state, retry a failed/interrupted execution and recover after server restart. This is a proposed design, not an existing implementation or approved user contract.

**Actors:** local operator U1; local application worker C3. Baseline: greenfield, no code or tests run.

**In scope:** loopback-only web UI, JSON HTTP API, one worker, durable SQLite state, validation, retry conflicts, visible errors and restart recovery. All five requirements R1-R5 are essential. The existing operating-system user controls access to the machine.

**Out of scope:** arbitrary shell commands, arbitrary URLs, multi-user authentication, remote access, cloud deployment, distributed queues, automatic retries, actual production job execution.

**Assumptions to review:** one server instance; predefined demonstration jobs are safe to re-run; one job at a time; no third-party services; use the existing project stack if it changes the feasible design. User must approve this scope before building. The example has no approval record.
