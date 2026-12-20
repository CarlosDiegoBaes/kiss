# orchestration

KISS is an engineering discipline, not an agent-count target. The parent owns the outcome.
Depth means reducing uncertainty before committing to a solution, not writing longer plans.

## Choose the smallest sufficient effort

| Mode | Trigger | Evidence before completion |
| --- | --- | --- |
| Direct | Local, understood, reversible change | Inspect affected paths; run the relevant check or disclose why it cannot run. |
| Substantial | New behavior, integration, multiple components or uncertain requirements | Acceptance contract, existing baseline, focused implementation, adversarial scenarios, appropriate integration checks. |
| Consequential | Auth, money, irreversible data, production infrastructure, shared contracts, security boundaries, or high uncertainty | Compare credible alternatives against evidence, investigate failure and recovery, independent review of the actual diff, prove boundary and recovery behavior in an authorized environment. |

Escalate when new evidence changes risk. Do not force elaborate steps on simple work or downgrade risky work to save time. A clear request can still be consequential.

## One acceptance contract

Before substantial implementation, write a compact contract in the working context:

- **Outcome:** user-visible result, scope and non-goals.
- **Requirements:** stable IDs with falsifiable expected behavior and negative cases; identify which requirements are essential.
- **Reality:** inspect the existing entry points, callers, data flow, constraints, baseline behavior and test commands. Verify unfamiliar APIs against authoritative version-appropriate documentation. Label assumptions; do not invent APIs, test results or requirements.
- **Risk:** what can break, how it could be detected, and how to recover safely. Identify any irreversible action or approval separately.
- **Evidence:** define the success oracle for each requirement before edits. Prefer observable behavior through actual boundaries. Use deterministic checks where available, independent review for consequential work and instrumented measurements for performance claims.

Keep one contract, not a plan for every agent. Revise it only for evidenced clarification, never to make failing implementation pass; retain original criteria and explain material changes. Do not treat an absence of failing tests as evidence that unspecified behavior is correct.

## Think deeply where it matters

Trace a suspected defect from symptom to cause: reproduce it, identify competing explanations, choose a test that distinguishes them, then fix the cause and prove the regression fails without the fix. For architecture, compare at least one credible alternative for consequential decisions where alternatives exist, then choose against actual constraints. Check the unhappy path: invalid input, authentication and authorization, state transitions, cancellation, timeouts, partial failures, retries, concurrency, data loss, compatibility and accessibility as applicable. Do not add speculative architecture or unrelated work.

## Delegation contract

The parent chooses direct work, parallel-think (independent hypotheses), divide-and-solve (disjoint scopes), fix-the-cause (defects), or build-break-fix (regression risk). Combine only for an uncovered risk.

Each delegation includes outcome, acceptance IDs, relevant context, allowed files/tools, dependencies, budget and evidence expected. Agents return status (complete/blocked/partial), findings, evidence, changed paths, risks and next steps. Independent reviewers receive requirements and the final candidate artifact, not author rationale or preferred verdict where avoidable. The parent reconciles competing findings using reproduction and integrates changes. Reviewers do not edit shared production files; separate writers receive disjoint ownership.

Default: three concurrent agents, three evidence-driven repair rounds shared across the task. Count repair attempts within the same gate; do not reset the budget by changing agent, workflow or skill. These are instruction limits, not runtime quotas. Reassign failed work once, preserve verified work, and stop at explicit blockers. Do not claim independence if review context was shared or if only self-review was available.

## Repair before reporting

Verification owns correction, not merely criticism. At meaningful integration checkpoints and before completion, inspect the task-owned diff against the original contract and existing style. Look for new prose comments/docstrings, duplicated or dead logic, speculative abstractions, needless fallbacks on already-validated paths, swallowed errors, hardcoded output, weakened tests and type-check suppressions. Delete or simplify only after checking actual callers, invariants and failure behavior. Write intent into names, types, tests and structure instead of prose pasted into source. Preserve required security checks, boundary validation, error recovery, license notices and tool directives. Do not mass-delete pre-existing human code or comments.

For every blocking finding, retain its acceptance ID, observed failure and original oracle. Reproduce the smallest failing case; trace actual call/state flow; distinguish a product defect, invalid test, evidence gap or genuine external blocker. Confirm the cause using a discriminating check when possible. Repair the implementation or strengthen a faulty oracle without changing the original promised behavior. Rerun the failing check, relevant regressions and any affected quality review on the final candidate. A failed check stays failed until evidence changes; an unknown stays unknown until meaningful evidence exists. For a repeated failure, test a different hypothesis or simplify the design; never retry blindly, suppress the failure, substitute a mock or add a comment explaining why it is acceptable.

Keep acceptance commands stable during repair: retain the initial plan hash and use the runner's plan-hash check on reruns when applicable. A legitimate correction to a flawed oracle must be explicitly recorded against the unchanged user requirement with a demonstration that the revised oracle detects the intended fault. Do not treat agent-generated notes, comments or a previous summary as user authorization. Continue work autonomously for in-scope, reversible engineering choices; only real missing permission, external prerequisites, consequential ambiguity or the bounded repair budget can block completion.

## One completion gate

For each requirement record pass, fail or unknown, with a reproduction or artifact, actual command and exit result where applicable, and any missing coverage. Evidence must correspond to the final candidate; if code, tests, configuration, dependency versions or environment changes could invalidate it, rerun affected checks after integration. Independently challenge weak tests; do not change a test merely to accept broken behavior. Treat unresolved defects and concrete slop introduced by the task as blocking until repaired, or report why verification remains partial.

A passing process proves only that its command exited successfully. Inspect whether tests actually observe requirements, execute nonzero meaningful assertions and exercise the intended boundary. Unit/mock results cannot prove a live integration, and source inspection cannot prove runtime, visual or deployed behavior. Use the optional verification runner to collect process evidence for approved commands; it does not establish semantic correctness by itself.

Only call the result complete when all essential requirements are supported and blocking review findings are resolved. Otherwise report partial/blocked with concrete missing evidence. Separate local verification, commit, push, deployment and post-deployment verification: each is a distinct claim requiring its own evidence and authorization. Do not deploy, publish, spend money, or perform destructive work unless authorized. A requested release requires the appropriate authorized release command, observed remote result and applicable smoke/recovery checks; never invent a release.

Use one final report: status, changes, acceptance evidence, unresolved findings and assumptions/decisions. For work without an authorized release, finish at verified local delivery.
