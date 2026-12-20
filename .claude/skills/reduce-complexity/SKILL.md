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
1. Inspect the task-owned diff, callers and invariants against [code standards](../../../CLAUDE.md#code-standards).
2. Identify unnecessary complexity and its actual cost.
3. Prefer the smallest simplification that preserves required behavior.
4. Apply scoped changes if authorized and rerun affected acceptance and adverse cases.
5. Compare the candidate to the baseline.

## Prevent the default mistake
Do not remove security, accessibility or error handling merely to reduce lines.

## Proof
Before/after diff, dependency counts where relevant and regression output.

## Stop and report
Stop when no justified simplification remains; report tradeoffs.
