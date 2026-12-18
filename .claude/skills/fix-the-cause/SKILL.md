---
name: fix-the-cause
description: "Reproducible defects or recurring failures; skip unrelated refactoring."
---

# fix-the-cause

## Prerequisites
Failing example, expected behavior and relevant logs.

## Procedure
1. Reproduce the failure before editing.
2. Trace inputs and state through the failing path.
3. Form competing causal hypotheses and test them.
4. Fix the earliest confirmed incorrect behavior within scope.
5. Add a regression test that fails without the fix.
6. Rerun the reproduction and affected checks.

## Prevent the default mistake
Do not mask symptoms with retries, broad exception handlers or arbitrary defaults unless justified and approved.

## Proof
Reproduction, causal trace, failing then passing regression output.

## Stop and report
Stop when cause and fix are verified or evidence is insufficient; report uncertainty.
