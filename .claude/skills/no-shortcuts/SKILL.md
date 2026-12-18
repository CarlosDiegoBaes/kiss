---
name: no-shortcuts
description: "Substantial implementation where scope can be silently reduced; skip read-only or trivial work."
---

# no-shortcuts

## Prerequisites
Original request, acceptance criteria, relevant code.

## Procedure
1. Enumerate requested capabilities and map each to an acceptance check.
2. Identify the hardest requirement and investigate feasibility before committing to a design.
3. Implement real behavior rather than substitutes; mark any explicitly authorized mock as such.
4. Inspect the diff for stubs, hardcoded outputs, disabled checks and swallowed errors.
5. Exercise each critical capability using representative inputs.
6. Compare delivered behavior against the original scope.

## Prevent the default mistake
Never silently downgrade scope, invent an MVP, weaken tests, or substitute mock success for real integration.

## Proof
Requirement-to-evidence matrix with actual runtime output or explicit unknowns.

## Stop and report
Stop at verified scope or a concrete blocker; report complete, failed and unverified requirements.
