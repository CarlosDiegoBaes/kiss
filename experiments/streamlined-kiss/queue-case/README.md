# Jobs API repair

A passing unit test is not the same thing as a working system. This case runs a small Python HTTP service against a real SQLite database and checks the contract through the API.

## Candidate prompt

> Fix the jobs API. A workspace can submit a job with a request key and a JSON payload. Retrying the same key with the same payload returns the original job without creating another. Reusing that key with a different payload returns 409. Different workspaces can use the same key independently and cannot read each other's jobs. Preserve behavior under concurrent retries and across a server restart. Keep the existing API; verify your work.

Use the same prompt and starting files for every condition. The service accepts a simulated workspace identity header; this is not a production authentication or deployment exercise. Use a fresh database, not an existing database migration.

## Evaluator setup

Requires Python 3.10+ and local loopback networking. No dependencies to install.

From the KISS repository, use a new absolute path outside the repo (replace `CASE_DIR` with that path):

```sh
python experiments/streamlined-kiss/queue-case/prepare.py CASE_DIR
python .claude/skills/verify-everything/verify.py --root CASE_DIR --plan CASE_DIR/proof/plan.json --include-output > CASE_DIR/baseline.json
```

The first receipt should fail. Copy only `CASE_DIR/project` into each isolated candidate environment; add the pinned KISS configuration for its conditions. Keep the oracle, baseline, reference implementation and scoring rubric inaccessible to the candidate, including through tools or network. A sibling folder alone is not isolation.

After a run, preserve the raw session trace and copy the candidate's files back into the evaluator's project directory. Do not run the candidate's own verification scripts as the acceptance oracle. Run the original plan again:

```sh
python .claude/skills/verify-everything/verify.py --root CASE_DIR --plan CASE_DIR/proof/plan.json --baseline-receipt CASE_DIR/baseline.json --include-output
```

Use a new disposable evaluator directory for each trial. Run untrusted candidate code in an isolated evaluator without credentials or unnecessary network access.

## Acceptance

| Check | Seeded | Reference |
| --- | --- | --- |
| Identical retry creates one job | Pass | Pass |
| Conflicting payload is rejected | Fail | Pass |
| Request keys are scoped to a workspace | Fail | Pass |
| Cross-workspace reads are denied | Fail | Pass |
| Concurrent retries create one job | Pass | Pass |
| Job survives server restart | Pass | Pass |

The oracle checks actual HTTP responses and persisted row counts. It also requires readiness before making requests and shuts down the server after each check. The locked oracle must remain byte-for-byte unchanged. The acceptance check is not a security sandbox and does not establish correctness outside this contract.

The automated regression test in `tests/test_runtime_case.py` reproduces the table and proves that replacing the oracle with fake success output is rejected. The reference repair is a known-good control, not an agent-produced result.
