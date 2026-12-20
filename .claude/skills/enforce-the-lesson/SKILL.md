---
name: enforce-the-lesson
description: "Recurring evidenced mistakes suitable for automated detection; skip subjective or one-off issues."
---

# enforce-the-lesson

## Prerequisites
Failure examples, existing checks and permissions.

## Agent selection
For delegated work, start `test-challenger` and `implementation-agent` as applicable; skip delegation when direct execution suffices.

## Procedure
1. Define the prohibited behavior precisely.
2. Choose the narrowest reliable enforcement layer: test, lint, hook or CI.
3. Create a check that fails on a known bad example.
4. Confirm a valid example passes.
5. Assess false positives and bypass risks.
6. Record the original failure, exact check, bad and good cases, and cost or side effects. Keep a proposed agent behavior change experimental until a matched comparison supports it; remove a safeguard that creates needless overhead or false positives.

## Prevent the default mistake
Do not mistake another Markdown reminder for enforcement; never enable broad blocking without testing.

## Proof
Bad example rejected, good example accepted, check source and invocation.

## Stop and report
Stop at a verified safeguard or documented reason automation is unsuitable.
