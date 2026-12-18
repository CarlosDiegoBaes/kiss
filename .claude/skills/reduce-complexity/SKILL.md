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
1. Inventory dependencies, abstractions and steps.
2. Identify the cost and purpose of each candidate.
3. Propose simpler alternatives preserving behavior.
4. Apply scoped changes only if authorized.
5. Run regression checks and compare complexity.

## Prevent the default mistake
Do not remove security, accessibility or error handling merely to reduce lines.

## Proof
Before/after diff, dependency counts where relevant and regression output.

## Stop and report
Stop when no justified simplification remains; report tradeoffs.
