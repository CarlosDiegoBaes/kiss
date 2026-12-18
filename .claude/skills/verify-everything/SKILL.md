---
name: verify-everything
description: "Use before declaring consequential work complete; skip exhaustive checks for simple informational answers."
---

# verify-everything

## Prerequisites
Acceptance criteria, changed artifacts and available checks.

## Procedure
1. Map each critical claim to a verification method.
2. Run relevant tests and inspect actual output.
3. Check integration and security boundaries where relevant.
4. Mark each criterion pass, fail or unknown.
5. Separate pre-existing failures from introduced failures.
6. Report evidence and untested surfaces.

## Prevent the default mistake
Never infer passing tests from code inspection or silently omit failed checks.

## Proof
Commands, exit status, file/line references and reproducible results.

## Stop and report
Stop after checks or blockers; report status per criterion.
