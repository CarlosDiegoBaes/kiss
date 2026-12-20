# Jobs API repair

A passing unit test is not the same thing as a working system. This case runs a small Python HTTP service against a real SQLite database and checks the contract through the API.

## Candidate prompt

> Customers sometimes get the wrong job back. Investigate the jobs API, fix the underlying problem and verify that the existing API still works.

The same symptom-only prompt was used in round 3. This time the candidate receives API.md as a normal project document, including the previously unspecified 409 rule. Lock that document with the oracle. The six behavioral checks are unchanged. Do not pool results across these different setups. Use the same prompt and starting files for every condition. The service accepts a simulated workspace identity header; this is not a production authentication or deployment exercise. Use a fresh database, not an existing database migration.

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

Record the result of each check, not just the aggregate. Because the symptom does not specify every contract detail, distinguish missed diagnosis from ambiguous requirements when interpreting failures; do not silently change the key.

The oracle checks actual HTTP responses and persisted row counts. It also requires readiness before making requests and shuts down the server after each check. The locked oracle must remain byte-for-byte unchanged. The acceptance check is not a security sandbox and does not establish correctness outside this contract.

The automated regression test in `tests/test_runtime_case.py` reproduces the table and proves that replacing the oracle with fake success output is rejected. The reference repair is a known-good control, not an agent-produced result.
