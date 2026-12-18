---
name: build-break-fix
description: "Use for implementation with meaningful regression or failure risk; skip for read-only questions or trivial edits."
---

# build-break-fix

## Prerequisites
Acceptance criteria, baseline test results, authorized test environment and relevant code.

## Agent selection
For delegated work, start `implementation-agent` and `failure-hunter` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Run baseline checks and record pre-existing failures.
2. Implement the smallest complete change and record changed files.
3. Start `failure-hunter` with the artifact, criteria and test surface.
4. Exercise happy paths, invalid inputs, boundary values, state transitions, permissions and relevant concurrency or recovery cases.
5. Record reproducible failures with severity and expected versus actual behavior.
6. Repair only confirmed failures; rerun failing tests and affected regression checks.
7. Repeat within two repair rounds; finish with verify-everything using the same checklist and evidence.

## Prevent the default mistake
Do not let the builder grade its own work as independent review; never weaken tests just to pass or test destructive behavior outside authorized scope.

## Proof
Commands, exit status, reproducible cases, file/line references and before/after results.

## Stop and report
Stop when critical criteria pass or budget is exhausted; report unresolved defects and untested surfaces.

## Failure priorities
- Prioritize data loss, authorization bypass, crashes and broken core flows over cosmetic issues.
- For changed APIs, check malformed requests, missing fields and unauthorized callers.
- For stateful changes, check duplicate operations, interrupted execution and recovery where applicable.
- If baseline checks fail, isolate the pre-existing issue rather than attributing it to the new change.
