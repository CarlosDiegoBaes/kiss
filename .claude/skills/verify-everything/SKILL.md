---
name: verify-everything
description: "Verify and repair substantial work until the original acceptance contract passes or a genuine blocker remains."
---

# verify-everything

## Prerequisites
Original acceptance IDs, candidate diff, baseline results, applicable test commands and authorized runtime. Identify essential requirements; keep the original acceptance commands and evidence available across repairs.

## Procedure
1. Reuse the acceptance contract. For each requirement, specify observable behavior, an adequate success oracle and negative/boundary cases. Locate the actual entry point and inspect assertions; a green build alone is not a behavior test.
2. Inspect the task-owned diff for unfinished behavior, invented assumptions, prose comments/docstrings, duplicate or dead logic, gratuitous fallbacks, type escapes, suppressed diagnostics, skipped/empty tests and misleading mocks. Use `evidence-checker` for consequential evidence gaps; retain real boundary checks and required directives. Do this at meaningful integration checkpoints, not only after all edits.
3. Run approved checks against the final integrated candidate. Exercise real boundaries and persisted state; distinguish local, mocked, integration, manual, and live evidence. Include type, lint, compatibility, security, accessibility or recovery checks as applicable. For repeatable command evidence, use the optional local runner described in RUNNER.md.
4. Use test-the-test only for important assertions with uncertain adequacy; prove the targeted fault is detected and restore it. Review changed tests for weakened expectations rather than trusting a larger test count.
5. For consequential work, obtain an independent `quality-judge` verdict on the actual final candidate and criteria. Use blind-review where context can be separated. If independent review is unavailable, report it as a gap, not a pass.
6. For each failure, unknown or concrete task-introduced slop finding, reproduce the smallest case and trace actual code/state to the cause; use `root-cause-investigator` if needed. Repair the cause, not the appearance of failure, with direct edits or `implementation-agent`. Replace unnecessary prose with clear executable structure, meaningful names and tests. Run the original failing check, affected regressions and applicable review again. Keep the original acceptance IDs and commands immutable across repair attempts; if a test oracle was demonstrably incorrect, record why and prove the corrected oracle detects the intended fault. Reuse only evidence still valid for the final candidate.
7. Within the shared three-round repair budget, take a different evidence-driven approach on a repeated failure. Do not hand a fixable local problem back to the human or explain it away in code comments. Stop only at verified acceptance, genuine missing permission/prerequisite, or exhausted budget; mark unresolved work fail/unknown.
8. Call the result complete only if every essential requirement has adequate evidence and blocking findings are resolved. Commit, push, deployment and live verification are separate claims requiring authorization and observed results.

## Prevent the default mistake
Do not silently reduce requirements, substitute mocks for integration, weaken tests, count skipped tests as success, or equate command exit zero with behavioral correctness. A receipt is only as good as its checks and declared candidate inputs. Never confuse comments, apologetic explanations, TODOs, disabled checks, or passing placeholder tests with implementation.

## Proof
Acceptance ID, expected versus observed behavior, executed command and exit status, actual output or reproduction, and relevant final file/line evidence. Record unrun or inconclusive checks as unknown; never fabricate artifacts.

## Stop and report
Stop at verified acceptance, genuine blocker or budget limit. Record the reproduced failure, causal check, repair and rerun for each blocking finding. State complete/partial/blocked, evidence and unresolved findings once; do not claim slop-free or correct beyond verified coverage.

## Human-readable verification
Trace criteria to plain-English test names and meaningful assertions. Check domain naming, explicit contracts, understandable control flow and failure states. Flag unjustified any, unsafe casts, suppressed diagnostics and needless OOP or abstraction. Require self-explanatory code without newly authored explanatory comments or narrative docstrings. Necessary legal/tool directives and existing human comments are not slop. Readability is not proof of correctness.
