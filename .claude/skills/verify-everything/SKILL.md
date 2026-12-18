---
name: verify-everything
description: "Use once for substantial completion claims; skip exhaustive checks for trivial work."
---

# verify-everything

## Prerequisites
Original requirements, diff, baseline and authorized runtime.

## Procedure
1. Reuse one acceptance checklist mapping each requested capability to observable behavior.
2. Start `evidence-checker` to inspect missing scope, stubs, hardcoded success, disabled validation and swallowed errors.
3. Exercise actual entry points, normal and failure paths and persisted state; distinguish mocks from live dependencies.
4. Check critical assertions; use test-the-test only if adequacy is uncertain.
5. Start `quality-judge` only if consequential work lacks an independent verdict.
6. Mark each criterion pass, fail or unknown; return failures within existing repair budget.

## Prevent the default mistake
Never silently reduce scope, substitute mocks for integration, weaken tests or equate compilation with behavior.

## Proof
Commands, exit status, observed outputs and file/line evidence.

## Stop and report
Stop at verified acceptance or blocker; report gaps once.

## Human-readable verification
Trace acceptance criteria to plain-English test names and meaningful assertions. Check domain naming, explicit contracts, understandable control flow and failure states. Flag unjustified any, unsafe casts, suppressed diagnostics and needless OOP or abstraction. Run or inspect actual type-check, lint and test evidence where available; distinguish passed, failed and not run. Readability is not proof of correctness.
