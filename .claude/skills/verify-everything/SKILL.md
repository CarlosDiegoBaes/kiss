---
name: verify-everything
description: "Use once for substantial completion claims; verify real behavior and final-artifact evidence, not only successful commands."
---

# verify-everything

## Prerequisites
Original acceptance IDs, final candidate diff, baseline results, applicable test commands and authorized runtime. Identify which requirements are essential.

## Procedure
1. Reuse the acceptance contract. For each requirement, specify observable behavior, an adequate success oracle and negative/boundary cases. Locate the actual entry point and inspect assertions; a green build alone is not a behavior test.
2. Use `evidence-checker` when scope or evidence adequacy merits independent scrutiny. Detect missing capabilities, stubs, hardcoded success, disabled validation, skipped/empty suites, swallowed errors and misleading mocks.
3. Run approved checks against the final integrated candidate. Exercise real boundaries and persisted state; distinguish local, mocked, integration, manual, and live evidence. Include type, lint, compatibility, security, accessibility or recovery checks as applicable. For repeatable command evidence, use the optional local runner described in RUNNER.md.
4. Use test-the-test only for important assertions with uncertain adequacy; prove the targeted fault is detected and restore it. Review changed tests for weakened expectations rather than trusting a larger test count.
5. For consequential work, obtain an independent `quality-judge` verdict on the actual final candidate and criteria. Use blind-review where context can be separated. If independent review is unavailable, report it as a gap, not a pass.
6. Record each criterion as pass, fail or unknown with evidence, coverage and limitations. Recheck after any relevant source, test, dependency, configuration or environment change. Repair blocking failures within the existing budget.
7. Call the result complete only if every essential requirement has adequate evidence and blocking findings are resolved. Commit, push, deployment and live verification are separate claims requiring authorization and observed results.

## Prevent the default mistake
Do not silently reduce requirements, substitute mocks for integration, weaken tests, count skipped tests as success, or equate command exit zero with behavioral correctness. A receipt is only as good as its checks and declared candidate inputs.

## Proof
Acceptance ID, expected versus observed behavior, executed command and exit status, actual output or reproduction, and relevant final file/line evidence. Record unrun or inconclusive checks as unknown; never fabricate artifacts.

## Stop and report
Stop at verified acceptance, explicit blocker or budget limit. State complete/partial/blocked, evidence, unresolved findings and unknowns once.

## Human-readable verification
Trace criteria to plain-English test names and meaningful assertions. Check domain naming, explicit contracts, understandable control flow and failure states. Flag unjustified any, unsafe casts, suppressed diagnostics and needless OOP or abstraction. Readability is not proof of correctness.
