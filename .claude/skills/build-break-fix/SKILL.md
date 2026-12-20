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
1. Trace existing behavior and run baseline checks; record pre-existing failures. Freeze acceptance IDs and negative cases. For a regression, demonstrate a meaningful failing test before the fix where feasible.
2. Implement the smallest complete change, preserving public contracts unless intentionally changed. Record changed files and why the design fits the evidence.
3. For consequential/risky changes use `failure-hunter` on the candidate artifact, criteria and actual boundary; otherwise exercise appropriate adverse scenarios directly.
4. Exercise happy paths, invalid inputs, boundary values, state transitions, permissions and relevant concurrency or recovery cases.
5. Record reproducible failures with severity and expected versus actual behavior.
6. Repair confirmed failures at their cause; rerun original failing tests and affected regression checks. Inspect at integration checkpoints for introduced slop and remove it without weakening behavior. Do not accept a disappearing symptom without checking the underlying invariant.
7. Repeat within the shared three-round repair budget, using a different causal hypothesis on repeated failure; finish with verify-everything on the final integrated candidate, using the same acceptance IDs. Obtain independent review for consequential work; invalidate affected evidence after repairs.

## Prevent the default mistake
Do not let the builder grade its own work as independent review; never weaken tests just to pass or test destructive behavior outside authorized scope.

## Proof
Commands, exit status, reproducible cases, file/line references and before/after results.

## Stop and report
Stop when all essential criteria have adequate evidence and blocking findings are resolved, or budget is exhausted; report unresolved defects and untested surfaces.

## Failure priorities
- Prioritize data loss, authorization bypass, crashes and broken core flows over cosmetic issues.
- For changed APIs, check malformed requests, missing fields and unauthorized callers.
- For stateful changes, check duplicate operations, interrupted execution and recovery where applicable.
- If baseline checks fail, isolate the pre-existing issue rather than attributing it to the new change.
