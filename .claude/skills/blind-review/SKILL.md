---
name: blind-review
description: "Use for independent review of consequential changes; skip for trivial edits or when required context cannot be separated."
---

# blind-review

## Prerequisites
Artifact or diff, acceptance criteria and relevant test commands.

## Agent selection
For delegated work, start `quality-judge` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Prepare a review packet with the final candidate artifact/diff, original acceptance IDs, constraints, relevant interfaces and actual baseline/test commands.
2. Withhold author rationale, prior verdicts and proposed fixes.
3. Start the `quality-judge` agent with only the review packet.
4. Require findings with severity, violated criterion, impact, reproduction or file/line evidence. Inspect missing behavior, security boundaries, compatibility, weak tests and recovery as applicable. Require pass/fail/unknown by criterion, not a stylistic verdict.
5. Collect the verdict before revealing author context; reconcile disputes using evidence. After repairs, re-review affected behavior and verify the final candidate. Report any loss of independence.

## Prevent the default mistake
Do not tell the reviewer why the change was made beyond the requirements; do not claim blindness if rationale was already visible.

## Proof
Reproducible command output or specific file and line; unsupported concerns are hypotheses.

## Stop and report
Stop after verdict and evidence reconciliation; report findings, coverage and any loss of independence.
