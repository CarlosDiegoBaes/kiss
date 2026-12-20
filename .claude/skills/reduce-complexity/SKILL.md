---
name: reduce-complexity
description: "Use when architecture or workflow has unnecessary overhead; skip when complexity is justified by requirements."
---

# reduce-complexity

## Prerequisites
Current design, behavior constraints and baseline checks.

## Agent selection
For delegated work, start `complexity-reducer` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Inspect the task-owned diff, its callers and invariants. Inventory dead/duplicated code, needless wrappers, fallbacks on validated paths, speculative abstractions, suppressions, narrative comments/docstrings and dependencies.
2. Identify the cost and purpose of each candidate.
3. Prefer deletion or clearer executable structure over another abstraction or explanatory comment. Preserve required boundary validation, recovery, compatibility, licensing and tool directives.
4. Apply scoped changes within authorization; if a behavior is wrong, fix its cause rather than documenting an excuse. Do not delete pre-existing comments or unrelated code without authorization.
5. Rerun original acceptance tests and relevant adverse cases; compare diff and complexity against the baseline. Flag any unresolved finding as a verification gap.

## Prevent the default mistake
Do not remove security, accessibility or error handling merely to reduce lines.

## Proof
Before/after diff, dependency counts where relevant and regression output.

## Stop and report
Stop when no justified simplification remains; report tradeoffs.
