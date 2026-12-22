---
name: verify-everything
description: "Verify and repair substantial work against its original acceptance contract."
---
# verify-everything

## Prerequisites
Acceptance IDs, baseline, candidate diff, approved checks and [orchestration budget](../../../orchestration/README.md).

## Procedure
1. Review the task-owned diff against [code standards](../../../CLAUDE.md#code-standards) and original criteria at meaningful checkpoints. Use `evidence-checker` for consequential evidence gaps.
   Apply the relevant [production engineering](PRODUCTION.md) checks; for consequential or explicit readiness assessment consider all nine dimensions and retain pass/fail/unknown/not-applicable evidence in the existing report.
2. Run actual entry points, relevant type/lint checks, boundaries, adverse cases and persisted behavior. For runtime behavior use the smallest existing way to start a fresh isolated instance, check readiness, exercise the public interface, observe the actual result and clean up. Exercise persistence or recovery when relevant. Do not substitute direct internal calls for user-facing evidence. Distinguish mock, integration, manual and live evidence; inspect assertions and test counts. Use [the runner](RUNNER.md) for executable receipts, output patterns and locked acceptance tests where appropriate.
3. Challenge weak critical assertions with test-the-test; never weaken tests, skip checks or substitute unconditional success.
4. Obtain independent `quality-judge` review for consequential work and substantial complete-product requests to challenge both correctness and quality. Inspect the actual user experience where relevant, not just the code. Reuse valid evidence; disclose unavailable review.
5. For each blocking finding or material in-scope quality shortcoming, reproduce it, trace the cause (use `root-cause-investigator` if useful), repair directly or with `implementation-agent`, and rerun original checks plus affected regressions/review. Try a distinct hypothesis on repetition. Preserve the original plan/locked tests; only correct a proven faulty oracle with traceable evidence. Continue evidence-driven repairs while meaningful improvement remains within the actual authorized constraints.
6. Reverify affected behavior in the final integrated candidate after material changes. Reuse valid passing evidence from unchanged candidates and inputs; do not repeat unchanged checks or independent reviews without a specific evidence gap. Run the required full suite at the appropriate final checkpoint. Do not confuse a successful process with proven behavior.

## Prevent the default mistake
A failure stays failed and an unknown stays unknown until evidence changes.

## Proof
Per requirement: expected/observed behavior, command/exit or artifact, coverage, pass/fail/unknown.

## Stop and report
Complete only when all essential requirements, blocking findings and material in-scope quality shortcomings are resolved. For substantial product work, a green suite is a minimum bar, not proof of excellence. Otherwise report partial/blocked, actual missing evidence and decisions. Distinguish local verification, commit, push, deployment and live checks; each requires observed evidence and authorization.
